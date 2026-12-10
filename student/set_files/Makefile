# Linux / macOS, inside this topic folder:
#   make      judge the whole topic (problem folders 01 ... 20)
#   make 5    judge problem 5 only   (make 05 works too)
#   make update   check for a new version now
PYTHON ?= python3
# Judge/ is in the package root: ../Judge from a topic folder, ../../Judge from a Mixed set (00_Mixed/M01)
JUDGE_PY := $(or $(firstword $(wildcard ../Judge/judge.py ../../Judge/judge.py)),../Judge/judge.py)
JUDGE  := $(PYTHON) $(JUDGE_PY)

all:
	@$(JUDGE)

1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 01 02 03 04 05 06 07 08 09:
	@$(JUDGE) $@

update:
	@$(JUDGE) --update

.PHONY: all update 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 01 02 03 04 05 06 07 08 09
