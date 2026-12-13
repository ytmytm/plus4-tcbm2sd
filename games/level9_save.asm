!cpu 6502
!to "save.bin", plain
directory = $f6e8
source = $50
length = $ab
filename = $af
last_size = save_size + 3 - 8*254
; Use the old I0 command body and the NOPs before the original SAVE.
*=$13da
    lda #10
    sta dir_sector
    lda #34
    sta first
    lda #4
    sta pages
    jmp start_save
    !fill $13f3-*,0
!pseudopc $11e5 {
    jmp $11fe
start_save:
    lda length
    beq rejected
    cmp #17
    bcs rejected
    jsr save
    bcs rejected
    cli
    jmp $127a
rejected:
    cli
    jmp $1213
    !fill $11fe-*,0
}
!pseudopc $06a5 {
!source "../../d80_save.asm"
}
