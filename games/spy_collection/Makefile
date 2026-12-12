PYTHON ?= python3
ACME ?= acme
EXOMIZER ?= exomizer
C1541 ?= c1541
export PYTHONDONTWRITEBYTECODE := 1

ROOT := $(CURDIR)
SOURCES := spy_collection.d64

.PHONY: all clean
.DELETE_ON_ERROR:

all: ../spy_collection.d80

../spy_collection.d80: Makefile build.py $(SOURCES) $(wildcard *.asm *.exo) ../battle_chess/build.py
	rm -rf build
	mkdir -p build
	$(EXOMIZER) raw -d -q -o build/selector.bin selector.bin.exo
	cd build && $(C1541) -format "spy collection,sc" d80 spy_collection.d80
	$(PYTHON) build.py image
	cd build && $(ACME) "$(ROOT)/boot.asm"
	cd build && $(C1541) spy_collection.d80 -write spy-collection.prg "spy collection"
	$(PYTHON) build.py finish
	cp build/spy_collection.d80 $@

clean:
	rm -rf build
