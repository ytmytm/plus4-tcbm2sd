!cpu 6502
!to "goonies.prg", cbm
*=$1001
    !word end
    !word 10
    !byte $9e
    !text "4109"
    !byte 0
end:
    !word 0
    sei
    lda #0
    sta $ff19
    sta $ff15
    lda #$0b
    sta $ff06
    ldx #$ff
install:
    lda resident,x
    sta $0600,x
    lda hooks,x
    sta $0700,x
    dex
    cpx #$ff
    bne install
    ldx #$ff
    txs
    lda #$41
    sta $05fe
    sta $05ff
    ldx #$ff
    ldy #$0f
    jmp $0600

resident:
!pseudopc $0600 {
    stx target
    sty target+1
    sei
    lda $05fe
    sta filename
    lda $05ff
    sta filename+1
    sta $ff3e
    lda #8
    jsr $ffb1
    lda #$6f
    jsr $ff93
    ldy #0
send:
    lda request,y
    jsr $ffa8
    iny
    cpy #5
    bne send
    jsr $ffae
    sta $ff3f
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
    lda $05ff
    cmp #$44
    beq module_return
    lda #0
    sta $ff19
    lda #$0b
    sta $ff06
    jmp $100d
module_return:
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

request: !text "U0"
    !byte $1f
filename: !text "AA"
phase: !byte 0
    !fill $0700-*,0
}

; The two original unpackers each jump through this page once.
hooks:
!pseudopc $0700 {
    lda #$10
    sta $108c
    lda #$07
    sta $108d
    jmp $100d
    !fill $0710-*,0
    sei
    sta $ff3f
    ; Keep the original initialization of page $fc before replacing the disk driver.
    ldx #0
move_fb:
    lda $5700,x
    sta $fc00,x
    inx
    bne move_fb
    lda #$4c
    sta $05fe
    lda #$44
    sta $05ff
    ldx #0
    ldy #$d1
    jsr $0600
    jmp $4000
    !fill $0800-*,0
}
