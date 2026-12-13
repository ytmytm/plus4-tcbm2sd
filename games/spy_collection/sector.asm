sector_io:
    php
    sei
    lda #$20
    ldx #$81
    jsr send
    lda #$6f
    ldx #$82
    jsr send
    ldy #0
command_bytes:
    lda request,y
    ldx #$83
    jsr send
    iny
    cpy #6
    bne command_bytes
    lda #$3f
    ldx #$81
    jsr send
    tay             ; send returns A=0
    sta $fef3
    sta $fef0
    sta $fef2
read_low:
    bit $fef2
    bmi read_low
    jsr receive
    lda #$40
    sta $fef2
    cpx #0
    bne done
read_high:
    bit $fef2
    bpl read_high
    jsr receive
    lda #0
    sta $fef2
    cpx #0
    bne done
    tya
    bne read_low
done:
    bit $fef2
    bpl done
    lda #$ff
    sta $fef3
    lda #$40
    sta $fef2
    plp
    tya
    cmp #1
    tax
    rts

receive:
    lda $fef0
    sta $f900,y
    iny
    lda $fef1
    and #3
    tax
    rts

send:
    sta value+1
    stx $fef0
ready:
    bit $fef2
    bmi ready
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

request:
    !text "U0"
    !byte 0
request_track: !byte 0
request_sector: !byte 0
    !byte 1
