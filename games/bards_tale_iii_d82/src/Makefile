KICKASS ?= ../../../loader/tools/KickAss.jar
JAVA ?= java
EXOMIZER ?= exomizer

ACME ?= acme
COMMON := ../../bards_tale_tcbm
CSORY := ../../bards_tale_iii/csory
ASSEMBLY := $(CSORY)/bardstale3-tcbmfast.asm
DISKS := $(foreach side,1 2 3 4,$(CSORY)/Bard's\ Tale\ III\ -\ Csory\ version\ -\ disk\ $(side).d64)

.PHONY: all campaign clean test
all: ../../bards_tale_iii.d82

bardstale3-d82.prg: $(ASSEMBLY) $(CSORY)/boot1.bin
	$(JAVA) -jar "$(KICKASS)" $< -odir "$(CURDIR)" :d82=1

reset.prg: bardstale3-d82.prg roster.bin $(COMMON)/character-disks/bt3-c64.d64 $(COMMON)/reset.asm $(COMMON)/tcbm.asm
	$(ACME) -I . -I $(COMMON) -f cbm -DGAME=3 -l reset.labels -o $@ $(COMMON)/reset.asm

bardstale3-d82-exo.prg: reset.prg
	$(EXOMIZER) sfx 9472 -t 4 -n -o $@ $<

bards_tale_iii.d82: bardstale3-d82-exo.prg build_d82.py $(CSORY)/add_credit.py $(DISKS)
	python3 build_d82.py

../../bards_tale_iii.d82: bards_tale_iii.d82
	cp $< $@

test: all
	python3 ../tests/test_vice.py
	python3 ../tests/test_trainer.py
	python3 ../tests/test_playthrough.py

campaign: all
	python3 ../tests/test_campaign.py

clean:
	rm -f reset.prg reset.labels bardstale3-d82.prg bardstale3-d82-exo.prg bardstale3-tcbmfast.sym bards_tale_iii.d82
