!cpu 6502
!to "load.bin", plain
*=$0648
    !word menu_irq  ; build.py installs this vector at $0314
load_file:
    pha
    cmp #0
    bne kernal
    stx destination
    sty destination+1
    lda $ae
    cmp #8
    bne kernal
    lda $ab
    cmp #3
    bne kernal
    ldy #1
    lda ($af),y
    cmp #$2c
    bne kernal
    iny
    lda ($af),y
    cmp #$53
    bne kernal
    jmp accepted
kernal:
    pla
    jmp $f04a

accepted:
    pla
    dey
    dey
    lda ($af),y
    sta filename
    lda $ad
    sta secondary
    php
    sei
    lda $ff13
    and #1
    sta rom_mapped
    sta $ff3e
    lda #8
    jsr $ffb1
    lda #$6f
    jsr $ff93
    ldy #0
command_bytes:
    lda request,y
    jsr $ffa8
    iny
    cpy #6
    bne command_bytes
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
    jmp transfer
transfer:
    jsr getbyte
    cpx #0
    bne error
    sta $9d
    jsr getbyte
    cpx #0
    bne error
    sta $9e
    lda secondary
    bne body_setup
    lda destination
    sta $9d
    lda destination+1
    sta $9e
body_setup:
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
    plp
    lda #0
    ldx $9d
    ldy $9e
    clc
    rts
error:
    jsr finish
    plp
    lda #4
    sec
    rts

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
finish_ack:
    bit $fef2
    bpl finish_ack
    lda #$ff
    sta $fef3
    lda rom_mapped
    beq ram_return
    sta $ff3e
ram_return:
    rts
request:
    !text "U0"
    !byte $1f
filename:
    !text "Z,S"
phase: !byte 0
secondary: !byte 0
destination: !word 0
rom_mapped: !byte 0

; The menu reuses $0340 before the race loader installs its new IRQ there.
; Acknowledge TED interrupts while the KERNAL is mapped in between.
menu_irq:
    asl $ff09
    jmp $fcc3
    !if * > $07ac { !error "loader overlaps game code" }
