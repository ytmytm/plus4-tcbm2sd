; U0 single-sector transfer, adapted from Dragon Wars D82.
; address_params supplies the physical track/sector in params+3 and +4.
data = $fef0
handshake = $fef2
direction = $fef3

write_block:
    ldy #0
    lda #$40
    sta handshake
write_pair:
write_load:
    lda $ffff,y
    sta data
    lda #0
    sta handshake
-   bit handshake
    bmi -
    iny
write_load_odd:
    lda $ffff,y
    sta data
    lda #$40
    sta handshake
-   bit handshake
    bpl -
    iny
    bne write_pair
    jmp finish

open_read:
    lda #0
    jsr send_params
    lda #0
    sta direction
    sta data
    sta handshake
    sta phase
    rts

receive:
    bit phase
    bvs receive_high
-   bit handshake
    bmi -
    lda data
    ldx #$40
    bne acknowledge
receive_high:
-   bit handshake
    bpl -
    lda data
    ldx #0
acknowledge:
    stx phase
    stx handshake
    rts

finish:
-   bit handshake
    bpl -
    lda #0
    sta data
    lda #$ff
    sta direction
    lda #$40
    sta handshake
    rts

send_params:
    sta params+2
    jsr address_params
    lda #$20
    ldx #$81
    jsr send
    lda #$6f
    ldx #$82
    jsr send
    ldy #0
-   lda params,y
    ldx #$83
    jsr send
    iny
    cpy #6
    bne -
    lda #$3f
    ldx #$81
send:
    stx data
-   bit handshake
    bmi -
    sta data
    lsr handshake
-   bit handshake
    bpl -
    ldx #0
    stx data
    lsr handshake
    rts

params: !byte $55,$30,0,0,0,1
phase: !byte 0
