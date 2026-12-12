PYTHON ?= python3
ACME ?= acme
C1541 ?= c1541
export PYTHONDONTWRITEBYTECODE := 1

ROOT := $(CURDIR)
SOURCES := goonies_1551.d64

.PHONY: all clean
.DELETE_ON_ERROR:

all: ../goonies.d80

../goonies.d80: Makefile build.py $(SOURCES) $(wildcard *.asm *.exo) ../battle_chess/build.py
	rm -rf build
	mkdir -p build
	cd build && $(ACME) "$(ROOT)/boot.asm" && $(ACME) -f plain -o levels.bin "$(ROOT)/levels.asm"
	$(PYTHON) build.py prepare
	cd build && $(C1541) -format "the goonies,g0" d80 goonies.d80
	cd build && $(C1541) goonies.d80 -write goonies.prg goonies
	$(PYTHON) build.py credit
	cd build && while IFS="$$(printf '\t')" read -r file name; do $(C1541) "goonies.d80" -write "$$file" "$$name" || exit $$?; done < files.txt
	cp build/goonies.d80 $@

clean:
	rm -rf build
