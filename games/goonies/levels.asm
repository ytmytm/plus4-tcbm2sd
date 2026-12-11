!cpu 6502
; The game calls $d100 directly with the destination in X/Y. Keep ROM banked out.
*=$d100
    stx target
    sty target+1
    sei
    lda $d098
    sta filename
    lda $d099
    sta filename+1
    lda #$20
    ldx #$81
    jsr send
    lda #$6f
    ldx #$82
    jsr send
    ldy #0
send_names:
    lda request,y
    ldx #$83
    jsr send
    iny
    cpy #5
    bne send_names
    lda #$3f
    ldx #$81
    jsr send
    lda #0
    sta phase
    sta $fef3
    sta $fef0
    lda #$40
    sta $fef2
idle:
    bit $fef2
    bpl idle
    ; Wait for the command channel to hand off to the fast stream.
    ldx #$40
settle:
    dex
    bne settle
    lda #0
    sta $fef2
    jsr getbyte
    cpx #0
    bne failed
    jsr getbyte
    cpx #0
    bne failed
    ldy #0
body:
    jsr getbyte
    cpx #2
    beq failed
    sta $ffff,y
target = *-2
    inc target
    bne next
    inc target+1
next:
    cpx #0
    beq body
    jsr finish
    lda #$0b
    sta $ff06
    rts
failed:
    jsr finish
error:
    inc $ff19
    jmp error

getbyte:
    lda phase
    bne high
low:
    bit $fef2
    bpl received
    lda $fef1
    and #3
    cmp #2
    bne low
    tax
    rts
high:
    bit $fef2
    bpl high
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
wait_ack:
    bit $fef2
    bpl wait_ack
    lda #$ff
    sta $fef3
    rts

send:
    sta value+1
    stx $fef0
listen:
    bit $fef2
    bmi listen
value:
    lda #0
    sta $fef0
    lsr $fef2
ack:
    bit $fef2
    bpl ack
    lda #0
    sta $fef0
    lsr $fef2
    rts

request: !text "U0"
    !byte $1f
filename: !text "AA"
phase: !byte 0
    !if * > $d200 { !error "loader exceeds its native page" }
