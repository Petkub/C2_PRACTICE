#!/usr/bin/env python3
"""Updates from every released version to this build (C2_PRACTICE_SRC plans/MIXED_REPLACE_9.md, decisions section 5).

  python3 tests/release_moves.py [NEW_BUILD]    (also run by tests/run_regression.py)

NEW_BUILD is a copy of this repo with a new build (default: this repo; or $REGRESSION_NEW_BUILD, e.g. a scratch
export). It is served over local HTTP as one version above every release. For each released version from 4.0.0 on
(every git tag v4.*, plus this repo's committed HEAD when its version has no tag yet), the package of that version
is built with that version's own tools/build_dist.py. The student writes code in every Mixed slot whose problem is
replaced by the new build and in 3 unchanged Mixed slots, and Judge/progress.json holds best scores for those
problems. One normal run of the old judge updates the package and follows the moves.

Expected:
- a replaced slot's code goes to <set>/old/<n>_<OldTitle>.cpp and the slot gets a fresh (empty) starter;
- unchanged slots keep their code;
- nothing new outside 00_Mixed/ except files the new manifest ships;
- no NN_Mixed_* folder and no old/ folder outside 00_Mixed/M<xx>/;
- progress.json is not touched, so old best scores stay under the old ids and none appear under the new ids;
- no file is lost: every file that was there (outside Judge/) is still there, or its bytes are somewhere in the
  package (a moved code file) or in Judge/.backup/ (a replaced or retired package file); a written topic file stays;
- the update run takes at most BUDGET seconds (local HTTP: a hang or a full re-read of the package shows here);
- a second run is quiet.

When the new build has the 9 ids of MIXED_REPLACE_9, each of the 9 old problems a version still has must be among
the replaced ones (4.5.3 already has the new 9).

Reordered problems (MIXED_FIX_460, 4.6.0): a problem whose English title (after RENAMED) is in the new build in
another slot keeps its id, so its code follows it to the new slot and its best score still counts. A re-titled
problem in the same slot keeps its code. When the new build has the 12 new ids of MIXED_FIX_460, the 12 old problems
must be among the replaced ones, the 19 reordered ones must move to their new slots, and the 5 re-titled ones must
stay.

Edge cases, on the newest released version:
- the old/ file already holds code: that file is kept, and the incoming file goes to <n>_<OldTitle>-2.cpp;
- the old/ file exists but is empty: it counts as a starter, and the incoming file takes its place, so no written
  code is lost;
- an untouched starter in a replaced slot: nothing is moved and no old/ file appears;
- (d) a replaced slot's file is the untouched template with the student's function above main(): it is code, so
  it goes to old/ like any other;
- (e) the old/ file holds such a file: it is code, so it is kept and the incoming file goes to -2.
(d) and (e) fail when the moves are decided by an updater before 4.6.3 (its starter test only looked at the end of
the file), so they also show that the moves run in the new build's code (the restarted judge), not in the old judge
that downloaded it."""
TEMPLATE_MAIN = "int32_t main() {\n    cin.tie(0); ios::sync_with_stdio(0);\n\n    return 0;\n}\n"
import functools, glob, hashlib, http.server, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, threading
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPLACE9 = {"M04/1": (4401, 4411), "M06/1": (4601, 4611), "M06/4": (4604, 4614), "M07/1": (4701, 4711),
            "M10/1": (5001, 5011), "M10/3": (5003, 5013), "M10/6": (5006, 5016), "M12/3": (5203, 5213),
            "M12/4": (5204, 5214)}
# MIXED_FIX_460 (4.6.0): old ids out (6 replaced, 6 changed), their new ids, reordered ids -> new slot, re-titled ids
FIX460_OUT = {4202, 4205, 4402, 4505, 4603, 5206, 4803, 4804, 4903, 4906, 5103, 5105}
FIX460_NEW = {4212, 4215, 4412, 4515, 4613, 4616, 4813, 4814, 4913, 4915, 5113, 5114}
FIX460_MOVED = {4302: "M03/1", 4303: "M03/2", 4301: "M03/3", 4504: "M05/3", 4503: "M05/4", 4605: "M06/4",
                4614: "M06/5", 4902: "M09/1", 4901: "M09/2", 4905: "M09/4", 4904: "M09/6", 5002: "M10/1",
                5011: "M10/2", 5016: "M10/5", 5005: "M10/6", 5102: "M11/1", 5101: "M11/2", 5106: "M11/5",
                5104: "M11/6"}
FIX460_RETITLED = {4104, 4206, 4602, 5004, 4406}
FAILED = []
BUDGET = 180            # seconds for one old judge's update run over local HTTP (about 5-20 s on a normal machine)
TOPIC_CODE = "04_Binary_Search/05/04-05.cpp"     # a topic slot the student wrote (no release moves topic problems)


def check(ok, name, detail=""):
    print(("  ok    " if ok else "  FAIL  ") + name + ("" if ok or not detail else "\n        " + str(detail)[:2000]))
    if not ok:
        FAILED.append(name)


def vkey(v):
    k = [int(x) for x in v.strip().lstrip("v").split(".")]
    while len(k) > 1 and k[-1] == 0:
        k.pop()
    return tuple(k)


def git(*args, binary=False):
    p = subprocess.run(["git", "-C", REPO, *args], capture_output=True)
    return p.stdout if binary else p.stdout.decode("utf-8", "replace")


def sources(new_problems=None):
    """[(label, git ref)] of every version >= 4.0.0, oldest first: each tag, and each VERSION a commit gave but no
    tag has (an unpushed release such as 4.5.2, newest commit of that version). A version whose problems.json has
    the same bytes as the build under test (new_problems) has nothing to move but is still updated (labelled
    "same problems"): every release must reach the new build."""
    if not os.path.exists(os.path.join(REPO, ".git")):      # a dir, or a file in a git worktree
        return []
    tags = [t for t in git("tag").split() if re.fullmatch(r"v[0-9]+(\.[0-9]+)*", t) and vkey(t) >= (4,)]
    out = [(t[1:], t) for t in tags]
    seen = {vkey(t) for t in tags}
    for c in git("log", "--format=%H", "--", "VERSION").split():     # newest first
        v = git("show", f"{c}:VERSION").strip()
        if v and vkey(v) >= (4,) and vkey(v) not in seen:
            seen.add(vkey(v))
            out.append((f"{v} ({c[:8]})", c))
    out.sort(key=lambda lr: vkey(lr[0].split()[0]))
    if new_problems is not None:      # nothing moves from these, but the update itself is still tested
        out = [(l + " (same problems)" if git("show", f"{r}:problems/batch/problems.json", binary=True) == new_problems
                else l, r) for l, r in out]
    return out


def load_layout(repo):
    sys.path.insert(0, os.path.join(repo, "tools"))
    try:
        import layout
        return layout
    finally:
        sys.path.pop(0)


def renamed_map(repo):
    """RENAMED of the new build's tools/build_manifest.py (old English title -> new English title)."""
    text = open(os.path.join(repo, "tools", "build_manifest.py"), encoding="utf-8").read()
    i = text.index("\nRENAMED = {") + len("\nRENAMED = ")
    depth, j = 0, i
    while True:
        depth += {"{": 1, "}": -1}.get(text[j], 0)
        j += 1
        if depth == 0:
            break
    import ast
    return ast.literal_eval(text[i:j])


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def read(path):
    try:
        with open(path, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return None


def snapshot(root):
    out = {}
    for dp, ds, fs in os.walk(root):
        if dp == root and "Judge" in ds:
            ds.remove("Judge")
        for n in fs:
            out[os.path.relpath(os.path.join(dp, n), root).replace(os.sep, "/")] = sha(os.path.join(dp, n))
    return out


def serve(folder):
    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(H, directory=folder))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}/"


def run_judge(root, args, url):
    env = dict(os.environ, JUDGE_UPDATE_URL=url, JUDGE_REPORT_URL="off")
    env.pop("JUDGE_NO_UPDATE", None)
    p = subprocess.run([sys.executable, os.path.join("Judge", "judge.py"), *args], cwd=root, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=900)
    return p.returncode, p.stdout.decode("utf-8", "replace")


def build_package(ref, tmp):
    """The student package of a git ref, built by that ref's own tools/build_dist.py."""
    src = os.path.join(tmp, "src")
    shutil.rmtree(src, ignore_errors=True)
    os.makedirs(src)
    with tarfile.open(fileobj=io.BytesIO(git("archive", ref, binary=True))) as t:
        t.extractall(src)
    out = os.path.join(tmp, "pkg")
    shutil.rmtree(out, ignore_errors=True)
    subprocess.run([sys.executable, os.path.join(src, "tools", "build_dist.py"), "--out", out, "--no-zip"], cwd=src,
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
    root = os.path.join(out, "C2_Practice")
    P = json.load(open(os.path.join(src, "problems", "batch", "problems.json"), encoding="utf-8"))
    shutil.rmtree(src, ignore_errors=True)
    return root, P


def new_release(new_build, tmp, above):
    """A copy of the new build with a VERSION above every release, its manifest rebuilt."""
    repo2 = os.path.join(tmp, "repo2")
    shutil.copytree(new_build, repo2, ignore=shutil.ignore_patterns(".git", "dist", "__pycache__"))
    v = ".".join(str(x) for x in above[:-1] + (above[-1] + 1,)) if len(above) > 1 else f"{above[0]}.0.1"
    with open(os.path.join(repo2, "VERSION"), "w") as f:
        f.write(v + "\n")
    subprocess.run([sys.executable, os.path.join(repo2, "tools", "build_manifest.py")], check=True,
                   stdout=subprocess.DEVNULL)
    return repo2, v


def one_update(label, ref, tmp, url, repo2, T, layout, renamed, edge=False):
    root, P = build_package(ref, tmp)
    print(f"From {label}" + (" (edge cases)" if edge else ""))
    here = {e["en"]: (pid, e) for pid, e in T.items()}
    mixed = {pid: e for pid, e in P.items() if re.match(r"^M[0-9]{2}/", e["dir"])}
    title = {pid: renamed.get(e["en"], e["en"]) for pid, e in mixed.items()}
    replaced = {pid: e for pid, e in mixed.items() if title[pid] not in here}
    moved = {pid: here[title[pid]] for pid, e in mixed.items()             # pid -> (new pid, new entry)
             if title[pid] in here and here[title[pid]][1]["dir"] != e["dir"]}
    stay = [pid for pid, e in sorted(mixed.items(), key=lambda kv: kv[1]["dir"])
            if title[pid] in here and here[title[pid]][1]["dir"] == e["dir"]]
    retitled = [pid for pid in stay if mixed[pid]["en"] != here[title[pid]][1]["en"]]
    keep = [stay[0], stay[len(stay) // 2], stay[-1]] if len(stay) >= 3 else stay
    keep = keep + [pid for pid in retitled if pid not in keep]
    if all(str(i) in T for i in FIX460_NEW) and "same problems" not in label:     # what changed from older versions
        miss = sorted(i for i in FIX460_OUT if str(i) in mixed and str(i) not in replaced)
        wrong = sorted(f"{i}->{moved[str(i)][1]['dir'] if str(i) in moved else mixed[str(i)]['dir']}" for i, d in FIX460_MOVED.items()
                       if str(i) in mixed and title[str(i)] == T.get(str(i), {}).get("en")
                       and (str(i) not in moved or moved[str(i)][1]["dir"] != d))
        lost = sorted(i for i in FIX460_RETITLED if str(i) in mixed and str(i) not in stay)
        check(not miss and not wrong and not lost,
              f"{label}: MIXED_FIX_460 classes: {sum(str(i) in replaced for i in FIX460_OUT)} old problems replaced, "
              f"{len(moved)} reordered, {len(retitled)} re-titled in place", f"miss {miss} wrong {wrong} lost {lost}")
    has9 = all(str(new) in T for _, new in REPLACE9.values())
    if has9:
        miss = [d for d, (old, _) in REPLACE9.items() if str(old) in mixed and str(old) not in replaced]
        check(not miss, f"{label}: every MIXED_REPLACE_9 slot of this version is replaced by the new build", miss)
    code = {pid: os.path.join(root, *layout.entry_code_path(pid, e).split("/")) for pid, e in mixed.items()}
    new_code = {pid: os.path.join(root, *layout.entry_code_path(np, ne).split("/")) for pid, (np, ne) in moved.items()}
    targets = {ne["dir"] for _, ne in moved.values()}         # slots that receive a reordered problem's code
    old_dst = {pid: os.path.join(root, *layout.dir_folder(e["dir"].split("/")[0]).split("/"), "old",
                                 layout.old_name(int(e["dir"].split("/")[1]), e["en"])) for pid, e in replaced.items()}
    written, starter, pre = {}, None, {}
    for pid in list(replaced) + list(moved) + keep:
        written[pid] = f"// {label}: my code for {mixed[pid]['dir']} {mixed[pid]['en']}\nint main() {{ return 0; }}\n"
    if edge:
        order = sorted((p for p in replaced if replaced[p]["dir"] not in targets), key=lambda p: replaced[p]["dir"])
        if len(order) >= 3:
            starter = order[2]                       # (c) an untouched starter: no code written
            del written[starter]
            pre[order[0]] = "// my earlier copy, already in old/\n"      # (a) the old/ file already holds code
            pre[order[1]] = ""                                           # (b) an empty file with that name
            if len(order) >= 5:                      # (d), (e): a function above an untouched template main()
                d_dir, e_dir = replaced[order[3]]["dir"], replaced[order[4]]["dir"]
                written[order[3]] = (f"#include <bits/stdc++.h>\nusing namespace std;\n\nint helper_{d_dir[1:3]}"
                                     f"_{d_dir[4:]}(int x) {{ return 2 * x; }}\n\n" + TEMPLATE_MAIN)
                pre[order[4]] = (f"#include <bits/stdc++.h>\nusing namespace std;\n\nint mine_{e_dir[1:3]}"
                                 f"_{e_dir[4:]}(int x) {{ return x; }}\n\n" + TEMPLATE_MAIN)
            for pid, text in pre.items():
                os.makedirs(os.path.dirname(old_dst[pid]), exist_ok=True)
                with open(old_dst[pid], "w", encoding="utf-8") as f:
                    f.write(text)
    starter_bytes = sha(code[starter]) if starter else None
    for pid, text in written.items():
        with open(code[pid], "w", encoding="utf-8") as f:
            f.write(text)
    topic_text = f"// {label}: my code for {TOPIC_CODE}\nint main() {{ return 0; }}\n"
    had_topic = os.path.isfile(os.path.join(root, *TOPIC_CODE.split("/")))
    if had_topic:
        with open(os.path.join(root, *TOPIC_CODE.split("/")), "w", encoding="utf-8") as f:
            f.write(topic_text)
    prog = os.path.join(root, "Judge", "progress.json")
    with open(prog, "w", encoding="utf-8") as f:
        json.dump({"version": 1, "problems": {pid: {"best": 100, "attempts": 3, "best_at": "2026-12-01 10:00:00"}
                                             for pid in list(replaced) + list(moved) + keep}}, f, indent=1)
    prog_sha = sha(prog)
    before = snapshot(root)
    t0 = time.time()
    rc, out = run_judge(root, ["--help", "--no-color"], url)
    dt = time.time() - t0
    check(rc == 0 and "restarting" in out, f"{label}: one normal run of the old judge installs the new build", out[-1500:])
    check(dt < BUDGET, f"{label}: the update run took {dt:.1f} s (budget {BUDGET} s)")
    if any(p != starter for p in replaced):
        check("Problems changed in this update" in out, f"{label}: the moves are printed once", out[-1500:])
    after = snapshot(root)
    m = json.load(open(os.path.join(repo2, "manifest.json"), encoding="utf-8"))
    shipped = set(m.get("managed", {})) | set(m.get("create_only", {}))
    bad = []
    for pid, e in sorted(replaced.items(), key=lambda kv: kv[1]["dir"]):
        if pid == starter:
            if not (read(code[pid]) is not None and sha(code[pid]) == starter_bytes and not os.path.exists(old_dst[pid])):
                bad.append(f"{e['dir']} untouched starter: moved or changed")
            continue
        want = old_dst[pid]
        if pre.get(pid):                              # (a): the earlier file stays, the incoming one gets -2
            if read(want) != pre[pid] or read(want[:-4] + "-2.cpp") != written[pid]:
                bad.append(f"{e['dir']} (a) old/ file taken: {os.listdir(os.path.dirname(want))}")
        elif read(want) != written[pid]:
            bad.append(f"{e['dir']}: {os.path.relpath(want, root)} = {read(want)!r}")
        if e["dir"] not in targets and read(code[pid]) != "":
            bad.append(f"{e['dir']}: slot not a fresh empty starter: {read(code[pid])!r}")
    n_moved = len([p for p in replaced if p != starter])
    check(not bad, f"{label}: {n_moved} replaced Mixed slots: the code is in <set>/old/<n>_<OldTitle>.cpp, "
          "a fresh empty starter in the slot" + (", edge cases (a) (b) (c)"
          + (" (d) (e)" if len(pre) >= 3 else "") + " as documented" if edge else ""), bad)
    check(all(read(code[pid]) == written[pid] for pid in keep),
          f"{label}: {len(keep)} unchanged Mixed slots keep their code ({', '.join(mixed[p]['dir'] for p in keep)})"
          + (f", {len(retitled)} of them re-titled" if retitled else ""))
    if moved:
        badm = [f"{mixed[p]['dir']} -> {ne['dir']}: {read(new_code[p])!r}" for p, (_, ne) in moved.items()
                if read(new_code[p]) != written[p]]
        check(not badm, f"{label}: {len(moved)} reordered Mixed problems: the code follows to the new slot", badm[:5])
        same = [p for p, (np, _) in moved.items() if np != p]
        check(not same, f"{label}: the reordered problems keep their ids (their best scores still count)", same)
    kept = set(after.values()) | set(snapshot(os.path.join(root, "Judge", ".backup")).values())
    lost = [p for p, h in before.items() if p not in after and h not in kept]
    check(not lost and read(os.path.join(root, *TOPIC_CODE.split("/"))) == (topic_text if had_topic else None),
          f"{label}: no file lost ({len(before)} files before; written code in {TOPIC_CODE} kept)", lost[:10])
    new = sorted(set(after) - set(before))
    stray = [p for p in new if not p.startswith("00_Mixed/") and p not in shipped]
    stray += [p for p in new if p.startswith("00_Mixed/") and p not in shipped
              and not re.fullmatch(r"00_Mixed/M[0-9]{2}/old/[0-9]+_[A-Za-z0-9]*(-[0-9]+)?\.cpp", p)]
    dirs = sorted({d for d, _, _ in os.walk(root) if os.path.basename(d) == "old"
                   and not re.fullmatch(r"00_Mixed/M[0-9]{2}/old", os.path.relpath(d, root).replace(os.sep, "/"))})
    mixed_top = [d for d in os.listdir(root) if re.match(r"^[0-9]{2}_Mixed_", d)]
    check(not stray and not dirs and not mixed_top,
          f"{label}: nothing new outside 00_Mixed/ but shipped files; no NN_Mixed_* folder, no stray old/ folder",
          f"stray {stray[:10]} old dirs {dirs} NN_Mixed {mixed_top}")
    P2 = json.load(open(prog, encoding="utf-8"))["problems"]
    new_ids = [p for p in T if p not in P and re.match(r"^M[0-9]{2}/", T[p]["dir"])]   # Mixed ids new in this build
    check(sha(prog) == prog_sha and not any(i in P2 for i in new_ids),
          f"{label}: progress.json untouched: old best scores stay under the old ids, none under the new ids")
    rc, out2 = run_judge(root, ["--help", "--no-color"], url)
    check(rc == 0 and "Problems changed in this update" not in out2 and "restarting" not in out2 and snapshot(root) == after,
          f"{label}: the second run is quiet and changes nothing", out2[-800:])
    shutil.rmtree(os.path.dirname(root), ignore_errors=True)
    return n_moved


def main(new_build=None):
    new_build = os.path.abspath(new_build or os.environ.get("REGRESSION_NEW_BUILD") or REPO)
    srcs = sources(open(os.path.join(new_build, "problems", "batch", "problems.json"), "rb").read())
    if not srcs:
        print("Release moves: no git tags here: skipped")
        return 0
    layout = load_layout(new_build)
    T = json.load(open(os.path.join(new_build, "problems", "batch", "problems.json"), encoding="utf-8"))
    renamed = renamed_map(new_build)
    top = max([vkey(v.split()[0]) for v, _ in srcs] + [vkey(open(os.path.join(new_build, "VERSION")).read())])
    tmp = tempfile.mkdtemp(prefix="judge_release_moves_")
    try:
        repo2, v = new_release(new_build, tmp, top)
        print(f"Release moves: every release -> this build ({new_build}) served as {v}")
        srv, url = serve(repo2)
        moved = {}
        for label, ref in srcs:
            moved[label] = one_update(label, ref, tmp, url, repo2, T, layout, renamed)
        label, ref = ([lr for lr in srcs if "same problems" not in lr[0]] or srcs)[-1]   # edge cases need moves
        one_update(label, ref, tmp, url, repo2, T, layout, renamed, edge=True)
        srv.shutdown()
        print("  replaced Mixed slots with code, per version: " + ", ".join(f"{k} {n}" for k, n in moved.items()))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 1 if FAILED else 0


if __name__ == "__main__":
    rc = main(sys.argv[1] if len(sys.argv) > 1 else None)
    print("All release-move checks passed." if not rc else f"{len(FAILED)} FAILED: " + ", ".join(FAILED))
    sys.exit(rc)
