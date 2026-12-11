!cpu 6502
!to "battle-chess.prg", cbm

* = $1001
    !word basic_end
    !word 10
    !byte $9e
    !text "4109"
    !byte 0
basic_end:
    !word 0
    jmp $2502

; The original first stage transfers this span to $2000 before running $2502.
* = $2000
    !bin "original-boot.bin", $300

* = $2300
bus_data = $fef0
bus_status = $fef1
bus_handshake = $fef2
bus_direction = $fef3
operation = $f0
buffer = $f1
track = $f3
sector = $f4
skip = $f5
io_status = $f6
side = $244d

; The original calls $23c9 with F0=1/2 for read/write, and uses carry for I/O
; errors and F1/F2 for the address adjusted by the skipped prefix of a sector.
sector_io:
    ; Keep the DAV/ACK exchange atomic during the game’s save and load menus.
    php
    sei
    lda buffer
    sec
    sbc skip
    sta buffer
    lda buffer+1
    sbc #0
    sta buffer+1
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
    cpy skip
    bcc skip_byte
    sta (buffer),y
skip_byte:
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
    sta io_status
    clc
    rts
!if * > $23c9 { !error "sector transfer overlaps original entry point" }
!fill $23c9-*, 0
    jmp sector_io

fail:
    plp
    lda #1
    sta io_status
    sec
    rts

; U0, operation, track, sector, count, on the ordinary TCBM command channel.
; The data stage above uses the TCBM2SD burst handshakes from Dragon Wars.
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

!if * > side { !error "TCBM2SD code overlaps original block reader" }
!fill side-*, 0
    !byte 0

* = $244e
    !bin "original-boot.bin",,$44e
