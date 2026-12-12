PYTHON ?= python3
ACME ?= acme
EXOMIZER ?= exomizer
C1541 ?= c1541
export PYTHONDONTWRITEBYTECODE := 1

ROOT := $(CURDIR)
SOURCES := myth_working.d64

.PHONY: all clean
.DELETE_ON_ERROR:

all: ../myth.d80

../myth.d80: Makefile build.py $(SOURCES) $(wildcard *.asm *.exo) ../battle_chess/build.py
	rm -rf build
	mkdir -p build
	$(EXOMIZER) raw -d -q -o build/startup.bin startup.bin.exo
	cd build && $(ACME) "$(ROOT)/load.asm"
	$(PYTHON) build.py prepare
	cd build && $(ACME) "$(ROOT)/boot.asm"
	$(EXOMIZER) sfx 0x100d -t4 -q -o build/myth.prg build/myth-start.prg
	cd build && $(C1541) -format "myth,my" d80 myth.d80
	cd build && $(C1541) myth.d80 -write myth.prg myth
	$(PYTHON) build.py credit
	cd build && $(C1541) myth.d80 -write myth-core.prg core
	mkdir -p build/original
	cd build/original && $(C1541) "$(ROOT)/myth_working.d64" -extract
	cd build && $(C1541) myth.d80 $(foreach name,0. 1. 2 gameinit b0-c0,-write "original/$(name)" "$(name)")
	cp build/myth.d80 $@

clean:
	rm -rf build
