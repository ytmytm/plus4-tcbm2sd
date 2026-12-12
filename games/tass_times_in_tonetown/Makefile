PYTHON ?= python3
ACME ?= acme
EXOMIZER ?= exomizer
C1541 ?= c1541
export PYTHONDONTWRITEBYTECODE := 1

ROOT := $(CURDIR)
SOURCES := tass_times_in_tonetown_1.d64 tass_times_in_tonetown_2.d64

.PHONY: all clean
.DELETE_ON_ERROR:

all: ../tass_times_in_tonetown.d80

../tass_times_in_tonetown.d80: Makefile build.py $(SOURCES) $(wildcard *.asm *.exo) ../battle_chess/build.py
	rm -rf build
	mkdir -p build
	cd build && $(ACME) -l io.labels "$(ROOT)/io.asm"
	$(PYTHON) build.py prepare
	$(EXOMIZER) sfx 0x2bd5 -t4 -q -o build/tass.prg build/payload.prg
	cd build && $(C1541) -format "tass times,tt" d80 tass.d80
	$(PYTHON) build.py image
	cd build && $(C1541) tass.d80 -write tass.prg "tass times"
	$(PYTHON) build.py finish
	cp build/tass.d80 $@

clean:
	rm -rf build
