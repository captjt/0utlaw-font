FAMILY ?= display
UV := uv

.PHONY: setup sources build proof specimens release qa dev tester clean help

help:
	@echo "Outlaw Type Foundry — Make targets"
	@echo "  make setup                  Install Python font toolchain via uv"
	@echo "  make sources [FAMILY=...]   Regenerate UFO 3 masters & Designspace from design/"
	@echo "  make build   [FAMILY=...]   Compile variable + static TTF/OTF/WOFF2 fonts"
	@echo "  make proof   [FAMILY=...]   Render HarfBuzz PNG & PDF proof sheets into proofs/"
	@echo "  make specimens              Re-render and publish README PNG & PDF specimens into docs/specimens/"
	@echo "  make release [VERSION=...]  Build, QA, and package downloadable zips into dist/"
	@echo "  make qa      [FAMILY=...]   Run structural checks & FontBakery QA"
	@echo "  make dev     [FAMILY=...]   Start live watch-rebuild + Bun type-tester (http://localhost:4390)"
	@echo "  make tester                 Run the Bun type-tester without file watching"
	@echo "  make clean                  Remove generated build/, proofs/, and dist/ outputs"

setup:
	$(UV) sync

sources:
	$(UV) run python families/$(FAMILY)/design/generate_sources.py

build:
	$(UV) run python scripts/build.py --family $(FAMILY)

proof:
	$(UV) run python scripts/proof.py --family $(FAMILY)

specimens:
	$(UV) run python scripts/proof.py --all --publish

release:
	$(UV) run python scripts/release.py $(if $(VERSION),--version $(VERSION),)

qa:
	$(UV) run python scripts/qa.py --family $(FAMILY)

dev:
	bun run tools/tester/server.ts --watch --family $(FAMILY)

tester:
	bun run tools/tester/server.ts --family $(FAMILY)

clean:
	rm -rf build proofs dist
