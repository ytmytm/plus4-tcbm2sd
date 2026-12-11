!cpu 6502
!to "load.bin", plain
; The game calls this from its ROM-enabled LOAD wrapper. Leave SAVE to the KERNAL.
*=$0700
    lda $ad
    beq kernal
    lda $ab
    cmp #1
    beq accepted
kernal:
    lda #0
    jmp $ffd5
accepted:
    ldy #0
    lda ($af),y
    sta filename
    sei
    lda #8
    jsr $ffb1
    lda #$6f
    jsr $ff93
    ldy #0
send_loop:
    lda request,y
    jsr $ffa8
    iny
    cpy #4
    bne send_loop
    jsr $ffae
    sta $ff3f
    lda #0
    sta $93
    sta $fef3
    lda #$40
    sta $fef2
wait_idle:
    bit $fef2
    bpl wait_idle
    ; Let the command channel release the bus before starting the fast stream.
    ldx #$40
settle:
    dex
    bne settle
    stx $fef2
    jsr getbyte
    cpx #0
    bne error
    sta $9d
    jsr getbyte
    cpx #0
    bne error
    sta $9e
    ldy #0
body:
    jsr getbyte
    cpx #2
    beq error
    sta ($9d),y
    inc $9d
    bne next
    inc $9e
next:
    cpx #0
    beq body
    lda #$40
    sta $90
    jsr finish
    txa
    clc
    rts
error:
    jsr finish
    lda #4
    sec
    rts

getbyte:
    lda $93
    bne wait_high
wait_low:
    bit $fef2
    bpl received
    lda $fef1
    and #3
    cmp #2
    bne wait_low
    tax
    rts
wait_high:
    bit $fef2
    bpl wait_high
received:
    lda $fef0
    pha
    lda $fef1
    and #3
    tax
    lda $93
    eor #$40
    sta $93
    sta $fef2
    pla
    rts
finish:
    lda #$40
    sta $fef2
    ldx #$40
finish_ack:
    dex
    bne finish_ack
    lda #$ff
    sta $fef3
    sta $ff3e
    rts
request:
    !text "U0"
    !byte $1f
filename: !byte 0
    !if * > $07cc { !error "loader overlaps game scratch memory" }
