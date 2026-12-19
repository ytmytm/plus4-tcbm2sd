PYTHON ?= python3
ACME ?= acme
EXOMIZER ?= exomizer
C1541 ?= c1541
export PYTHONDONTWRITEBYTECODE := 1

BT1_SOURCES := ../bards_tale_i/bards_tale_a.d64 ../bards_tale_i/bards_tale_b.g64
BT2_SOURCES := $(foreach side,1 2 3 4,../bards_tale_ii/Bard's\ Tale\ II\ -\ disk\ $(side).d64) Bard's\ Tale\ II\ (Dungeon\ Disk\ side\ 1).d64
COMMON := Makefile build.py loader.asm tcbm.asm sources.sha256

.PHONY: all clean originals
.DELETE_ON_ERROR:

all: ../Bards_Tale_I-tcbmfast.zip ../Bards_Tale_II-tcbmfast.zip originals

build/1/bardstale1-tcbmfast.d80: $(COMMON) g64.py game_i.asm reset.asm ateam.bin $(BT1_SOURCES)
	sha256sum -c sources.sha256
	rm -rf build/1
	mkdir -p build/1
	$(ACME) -I . -f plain -DGAME=1 -DBOOT_TRACK=1 -DBOOT_SECTOR=1 -l build/1/loader.labels -o build/1/loader.bin loader.asm
	$(ACME) -I . -f plain -l build/1/game_i.labels -o build/1/game_i.bin game_i.asm
	$(PYTHON) build.py prepare 1
	$(ACME) -I . -f cbm -DGAME=1 -l build/1/reset.labels -o build/1/reset.prg reset.asm
	$(EXOMIZER) sfx 8192 -t 4 -n -o build/1/boot.prg build/1/reset.prg
	$(C1541) -format "bards tale,bt" d80 $@
	$(PYTHON) build.py image 1
	$(C1541) -attach $@ -write build/1/boot.prg "bards tale"
	$(PYTHON) build.py finish 1

build/2/bardstale2-tcbmfast.d82: $(COMMON) reset.asm ateam2.bin $(BT2_SOURCES)
	sha256sum -c sources.sha256
	rm -rf build/2
	mkdir -p build/2
	$(ACME) -I . -f plain -DGAME=2 -DBOOT_TRACK=3 -DBOOT_SECTOR=0 -l build/2/loader.labels -o build/2/loader.bin loader.asm
	$(PYTHON) build.py prepare 2
	$(ACME) -I . -f cbm -DGAME=2 -l build/2/reset.labels -o build/2/reset.prg reset.asm
	$(EXOMIZER) sfx 9472 -t 4 -n -o build/2/boot.prg build/2/reset.prg
	$(C1541) -format "bards tale ii,bt" d82 $@
	$(PYTHON) build.py image 2
	$(C1541) -attach $@ -write build/2/boot.prg "bards tale ii"
	$(PYTHON) build.py finish 2

bardstale1-tcbmfast.d80: build/1/bardstale1-tcbmfast.d80
	cp $< $@

bardstale2-tcbmfast.d82: build/2/bardstale2-tcbmfast.d82
	cp $< $@

../Bards_Tale_I-tcbmfast.zip: bardstale1-tcbmfast.d80 release-i.txt package.py
	$(PYTHON) package.py $< release-i.txt $@

../Bards_Tale_II-tcbmfast.zip: bardstale2-tcbmfast.d82 release-ii.txt package.py
	$(PYTHON) package.py $< release-ii.txt $@

originals: ../Bards_Tale_I-fixed-g64.zip ../Bards_Tale_II-fixed-d64.zip

../Bards_Tale_I-fixed-g64.zip: repair_g64.py build.py g64.py $(BT1_SOURCES)
	mkdir -p build
	rm -f build/Bards_Tale_I-fixed-g64.zip
	$(PYTHON) repair_g64.py ../bards_tale_i build/Bards_Tale_I-fixed-g64.zip
	cp build/Bards_Tale_I-fixed-g64.zip $@

../Bards_Tale_II-fixed-d64.zip: repair_d64.py d64_repair.txt build.py $(BT2_SOURCES)
	mkdir -p build
	rm -f build/Bards_Tale_II-fixed-d64.zip
	$(PYTHON) repair_d64.py ../bards_tale_ii "Bard's Tale II (Dungeon Disk side 1).d64" build/Bards_Tale_II-fixed-d64.zip
	cp build/Bards_Tale_II-fixed-d64.zip $@

clean:
	rm -rf build
	rm -f bardstale1-tcbmfast.d80 bardstale2-tcbmfast.d82
