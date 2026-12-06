KICKASS ?= ../../../loader/tools/KickAss.jar
JAVA ?= java
EXOMIZER ?= exomizer

.PHONY: all clean test
all: ../../dragon_wars.d82

dragon_wars-d82.prg: dragon_wars-tcbmfast.asm paragraph-hooks.asm titlepic.asm boot2.bin $(wildcard bins/*.bin)
	$(JAVA) -jar $(KICKASS) $<

dragon_wars-d82-exo.prg: dragon_wars-d82.prg
	$(EXOMIZER) sfx 21504 -t 4 -x1 -s"ldx \#0 stx 65286" -f"sta 65342" -o $@ $<

dragon_wars.d82: dragon_wars-d82-exo.prg build_d82.py ending.py ending.bin paragraphs.py paragraphs.sgml.gz paragraph-reader.bin $(wildcard dragon_wars_[12345].d64)
	python3 build_d82.py

../../dragon_wars.d82: dragon_wars.d82
	cp $< $@

ending.bin: ending.asm
	acme -f plain -o $@ $<

paragraph-reader.bin: paragraph-reader.s paragraph-reader.cfg
	ca65 $< -o paragraph-reader.o
	ld65 -C paragraph-reader.cfg -o $@ paragraph-reader.o

test: all
	python3 test_mapping.py

clean:
	rm -f ending.bin paragraph-reader.o paragraph-reader.bin dragon_wars-d82.prg dragon_wars-d82-exo.prg dragon_wars.d82 dragon_wars-tcbmfast.sym
