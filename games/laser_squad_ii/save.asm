!cpu 6502
!to "save.prg", cbm
; Loaded only while the bitmap is blanked. The game redraws it on return.
*=$2000
directory = $2300
source = $d0
filename = $af
length = $ab
last_size = $8e20 - $3f00 + 3 - 79*254
    sei
    lda #1
    sta pages
    sta dir_sector
    sta length
    lda #<$9132
    sta filename
    lda #>$9132
    sta filename+1
    lda $9132
    and #7
    asl
    asl
    asl
    asl
    asl
    ora #2
    sta first
    lda #0
    sta source
    lda #$3f
    sta source+1
    jsr save
    jmp $0483
!source "../../d80_save.asm"
!if * > directory { !error "save driver overlaps directory buffer" }
