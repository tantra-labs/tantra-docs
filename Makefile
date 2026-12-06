.PHONY: help bootstrap bootstrap-dev build serve clean distclean api-docs design-sync stubs-sync conformance check

PYTHON ?= $(shell if [ -x ../.venv/bin/python ]; then echo ../.venv/bin/python; elif [ -x .venv/bin/python ]; then echo .venv/bin/python; else echo python3; fi)

help:
	@echo "make bootstrap        # create venv + install doc dependencies"
	@echo "make bootstrap-dev    # install dev doc extras"
	@echo "make build            # build documentation with mkdocs"
	@echo "make serve            # mkdocs live-reload dev server on :8000"
	@echo "make api-docs         # sync openapi.v2.json and regenerate api-reference.md"
	@echo "make design-sync      # sync canonical root ADRs into docs/design/"
	@echo "make stubs-sync       # sync tantra-ffi python stubs into stubs/tantra/"
	@echo "make conformance      # verify docs conformance with workspace"
	@echo "make check            # run all doc drift, naming, conformance, and strict build gates"
	@echo "make clean            # remove build artifacts"
	@echo "make distclean        # clean + remove .venv"

bootstrap:
	./scripts/bootstrap.sh

bootstrap-dev:
	./scripts/bootstrap.sh --dev

build:
	./scripts/build.sh

serve:
	./scripts/serve.sh

api-docs:
	$(PYTHON) scripts/gen_api_reference.py

design-sync:
	$(PYTHON) scripts/sync_design_docs.py

stubs-sync:
	$(PYTHON) scripts/sync_stubs.py

conformance:
	$(PYTHON) scripts/verify_conformance.py --strict

check:
	$(PYTHON) scripts/gen_api_reference.py --check
	$(PYTHON) scripts/sync_design_docs.py --check
	$(PYTHON) scripts/sync_stubs.py --check
	$(PYTHON) scripts/verify_conformance.py --strict
	$(PYTHON) -m mkdocs build --strict

clean:
	./scripts/clean.sh

distclean:
	./scripts/clean.sh --all --venv
