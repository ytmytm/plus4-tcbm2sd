PYTHON ?= python3
ACME ?= acme
EXOMIZER ?= exomizer
C1541 ?= c1541
export PYTHONDONTWRITEBYTECODE := 1

ROOT := $(CURDIR)
SOURCES := grand_prix_circuit_1551.d64

.PHONY: all clean
.DELETE_ON_ERROR:

all: ../grand_prix_circuit.d80

../grand_prix_circuit.d80: Makefile build.py $(SOURCES) $(wildcard *.asm *.exo) ../battle_chess/build.py
	rm -rf build
	mkdir -p build
	$(EXOMIZER) raw -d -q -o build/startup.bin startup.bin.exo
	cd build && $(ACME) "$(ROOT)/load.asm"
	$(PYTHON) build.py prepare
	cd build && $(ACME) "$(ROOT)/boot.asm"
	cd build && $(C1541) -format "grand prix,gp" d80 grand-prix.d80
	cd build && $(C1541) grand-prix.d80 -write grand-prix.prg "grand prix"
	$(PYTHON) build.py credit
	cd build && { \
		set --; \
		while IFS="$$(printf '\t')" read -r file name; do \
			set -- "$$@" -write "$$file" "$$name"; \
		done < files.txt; \
		$(C1541) grand-prix.d80 "$$@"; \
	}
	$(PYTHON) build.py records
	cd build && $(ACME) "$(ROOT)/results.asm"
	$(PYTHON) build.py results
	cd build && $(C1541) grand-prix.d80 -write i-patched "i,s"
	cp build/grand-prix.d80 $@

clean:
	rm -rf build
