PYTHON ?= python3
ACME ?= acme
EXOMIZER ?= exomizer
C1541 ?= c1541
export PYTHONDONTWRITEBYTECODE := 1

ROOT := $(CURDIR)
SOURCES := ingrids_back_1.d64 ingrids_back_2.d64

.PHONY: all clean
.DELETE_ON_ERROR:

all: ../ingrids_back.d80

../ingrids_back.d80: Makefile build.py $(SOURCES) $(wildcard *.asm) ../level9_directory.py ../level9_save.asm ../d80_save.asm ../d80_write.asm ../d80_save.py ../battle_chess/build.py
	rm -rf build
	mkdir -p build
	mkdir -p build/0 build/1
	cd build/0 && $(C1541) "$(ROOT)/ingrids_back_1.d64" -extract
	cd build/1 && $(C1541) "$(ROOT)/ingrids_back_2.d64" -extract
	cd build && $(ACME) "$(ROOT)/load.asm"
	cd build && $(ACME) -Dsave_size=2048 ../../level9_save.asm
	$(PYTHON) build.py prepare
	$(EXOMIZER) sfx 0x7400 -t4 -q -o build/loader.prg build/loader-patched.prg
	$(EXOMIZER) sfx 0x5000 -t4 -q -o build/intro.prg build/intro-patched.prg
	cd build && $(C1541) -format "DISKIngrid's Back,l9" d80 game.d80
	cd build && $(C1541) game.d80 -write loader.prg "ingrids back" -write intro.prg intro
	cd build && while IFS="$$(printf '\t')" read -r file name; do $(C1541) "game.d80" -write "$$file" "$$name" || exit $$?; done < files.txt
	$(PYTHON) build.py finish
	cp build/game.d80 $@

clean:
	rm -rf build
