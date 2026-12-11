!cpu 6502
!to "load.bin", plain
; The BIOS load wrapper resets KERNAL vectors at $0300 and reads the end address from $9d/$9e.
*=$0230
    sei
    sta $ff3f
    ldy #0
copy_name:
    lda ($af),y
    sta request+3,y
    iny
    cpy $ab
    bne copy_name
    iny
    iny
    iny
    sty request_end+1
    sta $ff3e
    lda #8
    jsr $ffb1
    lda #$6f
    jsr $ff93
    ldy #0
send_loop:
    lda request,y
    jsr $ffa8
    iny
request_end:
    cpy #0
    bne send_loop
    jsr $ffae
    sta $ff3f
    lda #0
    sta phase
    sta $fef3
    sta $fef0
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
    lda #0
    sta $fef2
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
error:
    jmp finish

getbyte:
    lda phase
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
    lda phase
    eor #$40
    sta phase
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
    !fill 4,0
phase: !byte 0
    !if * > $0300 { !error "loader overlaps the KERNAL vectors" }
