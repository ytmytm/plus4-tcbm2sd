; Publish the directory sector only after the data stream ends.
    jsr finish
    lda #39
    sta track
    lda dir_sector
    sta sector
    inc count
    lda #2
    jsr command
    ldy #0
publish:
    lda directory,y
    jsr low
    iny
    lda directory,y
    jsr high
    iny
    bne publish
    jsr finish
    clc
    rts
link:
    dec count
    beq last
    inc sector
    lda sector
    cmp #29
    bne +
    inc track
    lda #0
    sta sector
+   lda track
    jsr low
    lda sector
    jmp high
last:
    lda #0
    jsr low
    lda #last_size
    jmp high
low:
    sta data
    lda #0
    sta handshake
-   bit handshake
    bmi -
    rts
high:
    sta data
    lda #$40
    sta handshake
-   bit handshake
    bpl -
    rts
finish:
    lda #$40
    sta handshake
-   bit handshake
    bpl -
    lda #$ff
    sta direction
    rts

command:
    sta op
    lda #$20
    ldx #$81
    jsr send
    lda #$6f
    ldx #$82
    jsr send
    ldy #0
send_command_byte:
    lda request,y
    ldx #$83
    jsr send
    iny
    cpy #6
    bne send_command_byte
    lda #$3f
    ldx #$81
send:
    sta send_value+1
    stx data
send_ready:
    bit handshake
    bmi send_ready
send_value:
    lda #0
    sta data
    lsr handshake
send_ack:
    bit handshake
    bpl send_ack
    lda #0
    sta data
    lsr handshake
    rts

request: !text "U0"
op: !byte 0
track: !byte 0
sector: !byte 0
count: !byte 0
dir_sector: !byte 0
first: !byte 0
pages: !byte 0
magic: !text "U0SV"
!ifdef save_size {
    name = $12ea
} else {
name: !fill 16
}
