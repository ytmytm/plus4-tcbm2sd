PYTHON ?= python3
ACME ?= acme
C1541 ?= c1541
export PYTHONDONTWRITEBYTECODE := 1

ROOT := $(CURDIR)
SOURCES := battle_chess_1551_a.d64 battle_chess_1551_b.d64

.PHONY: all clean
.DELETE_ON_ERROR:

all: ../battle_chess.d80

../battle_chess.d80: Makefile build.py $(SOURCES) $(wildcard *.asm *.exo)
	rm -rf build
	mkdir -p build
	cd build && $(C1541) "$(ROOT)/battle_chess_1551_a.d64" -read "battle chess +4 " stage.prg
	$(PYTHON) build.py prepare
	cd build && $(ACME) "$(ROOT)/boot.asm" && $(ACME) "$(ROOT)/side.asm"
	cd build && $(C1541) -format "battle chess,bc" d80 battle-chess.d80
	$(PYTHON) build.py image
	cd build && $(C1541) battle-chess.d80 -write battle-chess.prg "battle chess"
	$(PYTHON) build.py finish
	cp build/battle-chess.d80 $@

clean:
	rm -rf build
