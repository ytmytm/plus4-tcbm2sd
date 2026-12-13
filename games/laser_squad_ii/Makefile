PYTHON ?= python3
ACME ?= acme
EXOMIZER ?= exomizer
C1541 ?= c1541
export PYTHONDONTWRITEBYTECODE := 1

ROOT := $(CURDIR)
SOURCES := laser_squad_ii.d64

.PHONY: all clean
.DELETE_ON_ERROR:

all: ../laser_squad_ii.d80

../laser_squad_ii.d80: Makefile build.py $(SOURCES) $(wildcard *.asm *.exo) ../battle_chess/build.py ../d80_save.asm ../d80_write.asm ../d80_save.py
	rm -rf build
	mkdir -p build
	$(EXOMIZER) raw -d -q -o build/startup.bin startup.bin.exo
	cd build && $(ACME) "$(ROOT)/load.asm"
	cd build && $(ACME) ../save.asm
	$(PYTHON) build.py prepare
	cd build && $(ACME) "$(ROOT)/boot.asm"
	cd build && $(C1541) -format "laser squad ii,ls" d80 laser-squad-ii.d80
	cd build && $(C1541) laser-squad-ii.d80 -write laser-squad.prg "laser squad ii" -write startup-core.bin b -write save.prg s $(foreach name,1 2 3 5 6,-write "$(name).prg" "$(name)")
	$(PYTHON) build.py finish
	cp build/laser-squad-ii.d80 $@

clean:
	rm -rf build
