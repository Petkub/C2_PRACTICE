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
- a second run is quiet.

When the new build has the 9 ids of MIXED_REPLACE_9, all 9 of its slots must be among the replaced ones.

Edge cases, on the newest released version:
- the old/ file already holds code: that file is kept, and the incoming file goes to <n>_<OldTitle>-2.cpp;
- the old/ file exists but is empty: it counts as a starter, and the incoming file takes its place, so no written
  code is lost;
- an untouched starter in a replaced slot: nothing is moved and no old/ file appears."""
import functools, glob, hashlib, http.server, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile, threading

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPLACE9 = {"M04/1": (4401, 4411), "M06/1": (4601, 4611), "M06/4": (4604, 4614), "M07/1": (4701, 4711),
            "M10/1": (5001, 5011), "M10/3": (5003, 5013), "M10/6": (5006, 5016), "M12/3": (5203, 5213),
            "M12/4": (5204, 5214)}
FAILED = []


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
    the same bytes as the build under test (new_problems) has nothing to move (e.g. HEAD once the new build is
    committed) and is left out."""
    if not os.path.isdir(os.path.join(REPO, ".git")):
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
    if new_problems is not None:
        same = [l for l, r in out if git("show", f"{r}:problems/batch/problems.json", binary=True) == new_problems]
        for l in same:
            print(f"  (skipped {l}: its problems.json is the build under test, nothing to move)")
        out = [(l, r) for l, r in out if l not in same]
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
    here = {e["en"] for e in T.values()}
    mixed = {pid: e for pid, e in P.items() if re.match(r"^M[0-9]{2}/", e["dir"])}
    replaced = {pid: e for pid, e in mixed.items() if renamed.get(e["en"], e["en"]) not in here}
    keep = [pid for pid, e in sorted(mixed.items(), key=lambda kv: kv[1]["dir"])
            if any(t["dir"] == e["dir"] and t["en"] == e["en"] for t in T.values())]
    keep = [keep[0], keep[len(keep) // 2], keep[-1]] if len(keep) >= 3 else keep
    has9 = all(str(new) in T for _, new in REPLACE9.values())
    if has9:
        miss = [d for d in REPLACE9 if any(e["dir"] == d for e in mixed.values())
                and not any(e["dir"] == d for e in replaced.values())]
        check(not miss, f"{label}: every MIXED_REPLACE_9 slot of this version is replaced by the new build", miss)
    code = {pid: os.path.join(root, *layout.entry_code_path(pid, e).split("/")) for pid, e in mixed.items()}
    old_dst = {pid: os.path.join(root, *layout.dir_folder(e["dir"].split("/")[0]).split("/"), "old",
                                 layout.old_name(int(e["dir"].split("/")[1]), e["en"])) for pid, e in replaced.items()}
    written, starter, pre = {}, None, {}
    for pid in list(replaced) + keep:
        written[pid] = f"// {label}: my code for {mixed[pid]['dir']} {mixed[pid]['en']}\nint main() {{ return 0; }}\n"
    if edge:
        order = sorted(replaced, key=lambda p: replaced[p]["dir"])
        if len(order) >= 3:
            starter = order[2]                       # (c) an untouched starter: no code written
            del written[starter]
            pre[order[0]] = "// my earlier copy, already in old/\n"      # (a) the old/ file already holds code
            pre[order[1]] = ""                                           # (b) an empty file with that name
            for pid, text in pre.items():
                os.makedirs(os.path.dirname(old_dst[pid]), exist_ok=True)
                with open(old_dst[pid], "w", encoding="utf-8") as f:
                    f.write(text)
    starter_bytes = sha(code[starter]) if starter else None
    for pid, text in written.items():
        with open(code[pid], "w", encoding="utf-8") as f:
            f.write(text)
    prog = os.path.join(root, "Judge", "progress.json")
    with open(prog, "w", encoding="utf-8") as f:
        json.dump({"version": 1, "problems": {pid: {"best": 100, "attempts": 3, "best_at": "2026-12-01 10:00:00"}
                                             for pid in list(replaced) + keep}}, f, indent=1)
    prog_sha = sha(prog)
    before = snapshot(root)
    rc, out = run_judge(root, ["--help", "--no-color"], url)
    check(rc == 0 and "restarting" in out, f"{label}: one normal run of the old judge installs the new build", out[-1500:])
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
        if read(code[pid]) != "":
            bad.append(f"{e['dir']}: slot not a fresh empty starter: {read(code[pid])!r}")
    n_moved = len([p for p in replaced if p != starter])
    check(not bad, f"{label}: {n_moved} replaced Mixed slots: the code is in <set>/old/<n>_<OldTitle>.cpp, "
          "a fresh empty starter in the slot" + (", edge cases (a) (b) (c) as documented" if edge else ""), bad)
    check(all(read(code[pid]) == written[pid] for pid in keep),
          f"{label}: {len(keep)} unchanged Mixed slots keep their code ({', '.join(mixed[p]['dir'] for p in keep)})")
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
    new_ids = [str(n) for _, n in REPLACE9.values()]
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
        label, ref = srcs[-1]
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
