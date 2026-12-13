; Common D80 writer. The caller supplies name, source, directory sector and
; slot range. Only entries reserved by d80_save.py may be written.
data = $fef0
handshake = $fef2
direction = $fef3

save:
    sei
    lda #$a0
    ldy #15
pad:
    sta name,y
    dey
    bpl pad
    ldy #0
copy:
    lda (filename),y
    sta name,y
    iny
    cpy length
    bne copy
read_directory:
    lda #39
    sta track
    lda dir_sector
    sta sector
    lda #1
    sta count
    lda #0
    jsr command
    lda #0
    sta direction
    sta data
    sta handshake
    tay
read_low:
    bit handshake
    bmi read_low
    lda data
    sta directory,y
    iny
    lda #$40
    sta handshake
read_high:
    bit handshake
    bpl read_high
    lda data
    sta directory,y
    lda #0
    sta handshake
    iny
    bne read_low
    jsr finish
    ldx first
check:
    ; X points to the file type. Bytes 22..25 hold the slot signature.
    inx
    inx
    inx
    ldy #3
signature:
    lda directory+22,x
    cmp magic,y
    bne fail
    dex
    dey
    bpl signature
    inx
    lda directory,x
    beq found
    ldy #0
compare:
    lda directory+3,x
    cmp name,y
    bne different
    inx
    iny
    cpy #16
    bne compare
    txa
    sec
    sbc #16
    tax
    jmp found
different:
    txa
    and #$e0
    clc
    adc #34
    tax
    cpx #226
    bcc check
    dec pages
    beq fail
    lda directory+1
    sta dir_sector
    jmp read_directory
fail:
    sec
    rts
found:
    lda directory+1,x
    sta track
    lda directory+2,x
    sta sector
    lda directory+28,x
    sta count
    lda #$82
    sta directory,x
    ldy #0
set_name:
    lda name,y
    sta directory+3,x
    inx
    iny
    cpy #16
    bne set_name
    lda #2
    jsr command
    ; A continuous U0 stream includes the DOS link pair for every block.
    jsr link
    lda source
    jsr low
    lda source+1
    jsr high
    ; Y includes the link and PRG header. Back up the pointer accordingly.
    sec
    lda source
    sbc #4
    sta source
    bcs +
    dec source+1
+   ldy #4
    bne payload
block:
    jsr link
    ldy #2
payload:
    lda (source),y
    jsr low
    iny
    lda (source),y
    jsr high
    iny
    bne payload
    clc
    lda source
    adc #254
    sta source
    bcc +
    inc source+1
+   lda count
    bne block
!ifdef save_size {
    ; Level 9 splits the writer across the resident loader and GAMEC.
    jmp publish_directory
    !fill $07cf-*,0
    !pseudopc $f977 {
publish_directory:
        !source "../../d80_write.asm"
        !if * > $fa50 { !error "save driver overflows GAMEC" }
    }
} else {
    !source "../../d80_write.asm"
}
