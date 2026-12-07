FAMILY ?= display
UV := uv

.PHONY: setup sources build proof specimens release install uninstall qa dev tester clean help

help:
	@echo "Outlaw Type Foundry — Make targets"
	@echo "  make setup                  Install Python font toolchain via uv"
	@echo "  make sources [FAMILY=...]   Regenerate UFO 3 masters & Designspace from design/"
	@echo "  make build   [FAMILY=...]   Compile variable + static TTF/OTF/WOFF2 fonts"
	@echo "  make proof   [FAMILY=...]   Render HarfBuzz PNG & PDF proof sheets into proofs/"
	@echo "  make specimens              Re-render and publish README PNG & PDF specimens into docs/specimens/"
	@echo "  make release [VERSION=...]  Build, QA, and package downloadable zips into dist/"
	@echo "  make install                Build all families and install variable TTFs into ~/Library/Fonts/Outlaw"
	@echo "  make uninstall              Remove locally installed fonts from ~/Library/Fonts/Outlaw"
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

install:
	$(UV) run python scripts/build.py --all --variable-only
	rm -rf "$(HOME)/Library/Fonts/Outlaw"
	mkdir -p "$(HOME)/Library/Fonts/Outlaw"
	cp build/*/variable/*.ttf "$(HOME)/Library/Fonts/Outlaw/"
	@echo "Installed variable fonts to ~/Library/Fonts/Outlaw/ (restart terminal/editor apps to pick up changes)."

uninstall:
	rm -rf "$(HOME)/Library/Fonts/Outlaw"
	@echo "Removed ~/Library/Fonts/Outlaw/"

qa:
	$(UV) run python scripts/qa.py --family $(FAMILY)

dev:
	bun run tools/tester/server.ts --watch --family $(FAMILY)

tester:
	bun run tools/tester/server.ts --family $(FAMILY)

clean:
	rm -rf build proofs dist
