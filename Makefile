# Chunter. make tape builds it, make test checks it, make run plays it.
# If sjasmplus isn't on your PATH: make tape SJASMPLUS=/where/you/put/sjasmplus

PYTHON ?= python3
FUSE ?=
START ?= The moon

venv := .venv
python := $(venv)/bin/python
export PYTHONPATH := $(CURDIR)/python
export START FUSE

.PHONY: help run say tape check-hash test test-all score speed pictures lint clean

help:           ## what there is
	@grep -hE '^[a-z-]+: .*##' $(MAKEFILE_LIST) | sed -E 's/:.*## +/\t/' | expand -t 14

run:            ## play the tape in Fuse, as a Spectrum 128
	@./spectrum/run.sh chunter.tap

say: $(venv)/ready  ## a go in Python, with no Spectrum: make say START="The moon"
	@$(python) -m chunter.say -- "$$START"

tape: $(venv)/ready  ## build the tape, build/chunter.tap
	$(python) -m chunter.build

check-hash: $(venv)/ready  ## is the tape you built the one that's out?
	$(python) -m chunter.build --check

test: $(venv)/ready  ## the Spectrum against Python, the keys, the sound, the screen and the tape
	$(python) -m pytest -q -m "not slow"

test-all: $(venv)/ready  ## those and the slow ones
	$(python) -m pytest -q

score: $(venv)/ready  ## how good it is, in bits a letter
	$(python) -m chunter.measure.score

speed: tape     ## how quick it is
	$(python) -m chunter.measure.speed

pictures: tape  ## draw the README's drawings again
	$(python) -m chunter.pictures.drawings
	$(python) -m chunter.pictures.tries
	$(python) -m chunter.pictures.robot

lint: $(venv)/ready  ## what looks at every commit, on everything now
	$(python) -m pip install -q pre-commit
	$(venv)/bin/pre-commit run --all-files

clean:          ## throw away what was built. It leaves .venv
	rm -rf build .pytest_cache .ruff_cache
	find python tests -name __pycache__ -type d -prune -exec rm -rf {} +

# SkoolKit's built here and not taken from a cache, because a copy that was built with no C compiler can't run the tests.
$(venv)/ready: requirements.txt
	$(PYTHON) -m venv $(venv)
	$(python) -m pip install -q --disable-pip-version-check --no-cache-dir --no-binary skoolkit -r requirements.txt
	@touch $@
