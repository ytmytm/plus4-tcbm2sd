; Execute all read probes without repeated monitor stops in the transfer loop.
!cpu 6502
*=$0300
    sei
    lda #0
    sta $ff3f
    sta index
    lda #$c8
    sta copy+2
next:
    ldx index
    lda sides,x
    sta $f5df
    lda blocks_lo,x
    sta $d8
    lda blocks_hi,x
    sta $d9
    lda #1
    sta $d5
    lda #0
    sta $d6
    lda #$56
    sta $d7
    jsr $ff9f
    ldy #0
copy_loop:
    lda $5600,y
copy:
    sta $c800,y
    iny
    bne copy_loop
    inc copy+2
    inc index
    lda index
    cmp #probe_count
    bne next
finished:
    jmp finished
index: !byte 0
!source "probes.inc"
