!cpu 6502
!to "tass-io.bin", plain
*=$c6b6
bus_data=$fef0
bus_status=$fef1
bus_handshake=$fef2
bus_direction=$fef3
operation=$42
buffer=$44
track=$c603
sector=$c604
side=$c605
send_command:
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
    stx bus_data
send_ready:
    bit bus_handshake
    bmi send_ready
send_value:
    lda #0
    sta bus_data
    lsr bus_handshake
send_ack:
    bit bus_handshake
    bpl send_ack
    lda #0
    sta bus_data
    lsr bus_handshake
    rts

request: !text "U0"
command_op: !byte 0
command_track: !byte 0
command_sector: !byte 0
    !byte 1

    !if * > $c700 { !error "command sender overlaps transfer" }
*=$c700
sector_io:
    ; Keep the DAV/ACK exchange atomic during the game’s save and load menus.
    php
    sei
    cld
    lda track
    clc
    adc side
    sta command_track
    lda sector
    sta command_sector
    lda operation
    and #2
    sta command_op
    jsr send_command
    ldy #0
    lda command_op
    bne write_sector

    sta bus_direction
    sta bus_data
    sta bus_handshake
read_sector:
    bit bus_handshake
    bmi read_sector
    jsr read_byte
    lda #$40
    sta bus_handshake
    txa
    and #3
    bne finish
read_high:
    bit bus_handshake
    bpl read_high
    jsr read_byte
    lda #0
    sta bus_handshake
    txa
    and #3
    bne finish
    tya
    bne read_sector
    lda #3
    bne finish

read_byte:
    lda bus_data
    sta (buffer),y
    iny
    ldx bus_status
    rts

write_sector:
    lda (buffer),y
    sta bus_data
    iny
    lda #0
    sta bus_handshake
write_low:
    bit bus_handshake
    bmi write_low
    lda bus_status
    and #3
    bne finish
    lda (buffer),y
    sta bus_data
    iny
    lda #$40
    sta bus_handshake
write_high:
    bit bus_handshake
    bpl write_high
    lda bus_status
    and #3
    bne finish
    tya
    bne write_sector
    ; Some TCBM2SD backends clear EOI after the last write ACK.
    lda #3

    jmp finish
    !fill $c79a-*,0
    jmp sector_io
finish:
    tax
finish_ack:
    bit bus_handshake
    bpl finish_ack
    lda #0
    sta bus_data
    lda #$ff
    sta bus_direction
    lda #$40
    sta bus_handshake
    cpx #3
    bne fail
    tya
    bne fail
    plp
    lda #0
    tax
    clc
    rts
fail:
    plp
    inc $ff19
    sec
    rts
switch_side:
    lda #39
    sta side
    jmp sector_io
    !if * > $c7e0 { !error "sector transfer overlaps track table" }
