PYTHON ?= python3
ACME ?= acme
EXOMIZER ?= exomizer
C1541 ?= c1541
export PYTHONDONTWRITEBYTECODE := 1

ROOT := $(CURDIR)
SOURCES := zador.d64
FILES := core ed es ess ls sf sh sp ss s1 s2 s3 s4 s5 s6 s7 s8 w1 w2 w3 w4 w5 w6 w7 w8

.PHONY: all clean
.DELETE_ON_ERROR:

all: ../lands_of_zador.d80

../lands_of_zador.d80: Makefile build.py $(SOURCES) $(wildcard *.asm *.exo) ../battle_chess/build.py
	rm -rf build
	mkdir -p build
	cd build && $(C1541) "$(ROOT)/zador.d64" -extract
	cd build && $(EXOMIZER) desfx -q -o boot-decoded.prg boot
	cd build && $(ACME) "$(ROOT)/load.asm" && $(ACME) "$(ROOT)/boot.asm"
	$(PYTHON) build.py prepare
	cd build && $(C1541) -format "zador,16" d80 zador.d80
	cd build && $(C1541) zador.d80 -write zador.prg zador
	$(PYTHON) build.py credit
	cd build && $(C1541) zador.d80 $(foreach name,$(FILES),-write "$(name)" "$(name)")
	cp build/zador.d80 $@

clean:
	rm -rf build
