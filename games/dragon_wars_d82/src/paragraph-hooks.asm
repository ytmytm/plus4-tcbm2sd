// The original allocator's exclusive upper sentinel was $F500.
// One page holds the hooks while the VM is suspended inside a paragraph.
.segment HeapLimit [start=$c161]
.byte $f4
.segment TextHook [start=$476c]
jmp ParagraphText
.segment NumberHook [start=$487c]
jmp ParagraphNumber
.segment InputHook [start=$45cb]
jsr ParagraphInput
.segment PostHook [start=$45f2]
jmp ParagraphPost
nop

.segment ParagraphResident [start=$a000]
ResidentSource:
.pseudopc $f400 {
ParagraphText:
    stx $486a
    sty $486b
    stx compare+1
    sty compare+2
    ldy #10
compare:
    lda $ffff,y
    cmp prefix,y
    bne !done+
    dey
    bpl compare
    sty captured
!done:
    jmp $4772

ParagraphNumber:
    stx $7a
    sty $7b
    lda captured
    beq !done+
    lda #0
    sta captured
    cpy #0
    bne !done+
    cpx #1
    bcc !done+
    cpx #148
    bcs !done+
    stx pending
!done:
    jmp $4880

ParagraphInput:
    lda pending
    beq !ordinary+
    php
    cld
    lda $ff
    pha
    lda $f5df
    pha
    ldx #4
!:  lda $d5,x
    pha
    dex
    bpl !-
    lda #0
    sta $265c
    ldy #5
    ldx #0
    jsr LoadPages
    lda pending
    jsr $0d00
    ldy #0
    ldx #$4a
    jsr LoadPages
    jsr $3c97
    ldx #0
!:  pla
    sta $d5,x
    inx
    cpx #5
    bne !-
    pla
    sta $f5df
    pla
    sta $ff
    plp
    rts
!ordinary:
    jmp $25d9

LoadPages:
    sty $f5df
    stx $d8
    lda #0
    sta $d6
    sta $d9
    lda #1
    sta $d5
    lda #$0d
    sta $d7
!:  jsr $ff9f
    inc $d8
    inc $d7
    lda $d7
    cmp #$11
    bne !-
    rts

ParagraphPost:
    lda pending
    beq !ordinary+
    lda #0
    sta pending
    bit $6e
    bpl !key+
    lda #$9b
    jmp $4654
!ordinary:
    bit $6e
    bpl !key+
    jmp $45f6
!key:
    jmp $4625
prefix: .byte $f4,$4c,$22,$86,$02,$88,$91,$11,$41,$21,$00
captured: .byte 0
pending: .byte 0
.errorif * > $f500, "Paragraph hooks exceed reserved page"
}
