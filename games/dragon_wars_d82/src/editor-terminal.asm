; The SJ/Amok UI keeps its C64 screen and cursor contract, mapped to TED.
; IRQs stay masked while the editor owns the original UI's zero-page workspace.
TerminalInit:
    sei
    sta $ff3f
    lda #$ff
    sta $ff0c
    sta $ff0d
    lda #$1b
    sta $ff06
    lda #8
    sta $ff07
    lda #$60
    sta $ff14
    lda #$d4
    sta $ff13
    lda #$c4
    sta $ff12
    lda #0
    sta $ff15
    sta $ff19
    sta Reverse
    sta LastKey
    lda #$71
    sta Ink
    jmp Clear

Print:
    sta String+1
    sty String+2
String:
    lda $ffff
    beq PrintDone
    jsr PutChar
    inc String+1
    bne String
    inc String+2
    bne String
PrintDone: rts

PutChar:
    sta Character
    txa
    pha
    tya
    pha
    lda Character
    cmp #147
    beq ClearChar
    cmp #19
    beq HomeChar
    cmp #13
    beq Newline
    cmp #18
    bne +
    jmp ReverseOn
+
    cmp #146
    bne +
    jmp ReverseOff
+
    cmp #157
    bne +
    jmp LeftChar
+
    cmp #29
    beq RightChar
    cmp #17
    beq DownChar
    cmp #145
    beq UpChar
    cmp #$20
    bcs +
    jmp CharDone
+
    cmp #$80
    bcc Printable
    cmp #$a0
    bcs +
    jmp CharDone
+
    cmp #$c0
    bcs Uppercase
    and #$7f
    bpl CodeReady
Uppercase:
    and #$7f
    bpl CodeReady
Printable:
    cmp #$40
    bcc CodeReady
    cmp #$60
    bcc +
    and #$5f
    bpl CodeReady
+
    and #$3f
CodeReady:
    ora Reverse
    ldy $d3
    sta ($d1),y
    jsr AdvanceCursor
    jmp CharDone
ClearChar:
    jsr Clear
    jmp CharDone
HomeChar:
    lda #0
    sta Row
    sta $d3
    jsr RowPointer
    jmp CharDone
Newline:
    lda #0
    sta $d3
DownChar:
    inc Row
    lda Row
    cmp #25
    bcc NewRow
    lda #24
    sta Row
NewRow:
    jsr RowPointer
    jmp CharDone
UpChar:
    lda Row
    beq CharDone
    dec Row
    bpl NewRow
RightChar:
    jsr AdvanceCursor
    jmp CharDone
LeftChar:
    lda $d3
    beq CharDone
    dec $d3
    jmp CharDone
ReverseOn:
    lda #$80
    sta Reverse
    bne CharDone
ReverseOff:
    lda #0
    sta Reverse
CharDone:
    pla
    tay
    pla
    tax
    lda Character
    rts
AdvanceCursor:
    inc $d3
    lda $d3
    cmp #40
    bcc CursorDone
    lda #0
    sta $d3
    inc Row
    lda Row
    cmp #25
    bcc RowPointer
    dec Row
RowPointer:
    lda #0
    sta $d1
    lda #$64
    sta $d2
    ldx Row
    beq CursorDone
AddRow:
    clc
    lda $d1
    adc #40
    sta $d1
    bcc NextRow
    inc $d2
NextRow:
    dex
    bne AddRow
CursorDone: rts
Plot:
    bcs ReadCursor
    stx Row
    sty $d3
    jmp RowPointer
ReadCursor:
    ldx Row
    ldy $d3
    rts
Clear:
    ldx #0
ClearLoop:
    lda #$20
    sta $6400,x
    sta $6500,x
    sta $6600,x
    sta $6700,x
    lda Ink
    sta $6000,x
    sta $6100,x
    sta $6200,x
    sta $6300,x
    inx
    bne ClearLoop
    stx Row
    stx $d3
    jmp RowPointer

GetKey:
    txa
    pha
    tya
    pha
    ; TED blinks the cursor without IRQs; follow the original UI's input position.
    clc
    lda $d1
    adc $d3
    sta $ff0d
    lda $d2
    adc #0
    and #3
    sta $ff0c
    ldx #0
    lda #$fe
    sta KeyRow
ScanRow:
    lda KeyRow
    sta $fd30
    sta $ff08
    lda $ff08
    eor #$ff
    ldy #8
ScanColumn:
    lsr
    bcs FoundKey
    inx
    dey
    bne ScanColumn
    asl KeyRow
    inc KeyRow
    cpx #64
    bne ScanRow
    lda #0
    sta LastKey
    beq KeyReturn
FoundKey:
    lda KeyTable,x
    beq KeyReturn
    cmp LastKey
    beq NoKey
    sta LastKey
    bne KeyReturn
NoKey: lda #0
KeyReturn:
    sta KeyValue
    pla
    tay
    pla
    tax
    lda KeyValue
    rts
KeyTable:
    !byte $14,13,0,0,0,0,0,'@'
    !text "3WA4ZSE"
    !byte 0
    !text "5RD6CFTX7YG8BHUV9IJ0MKON"
    !byte 17,'P','L',145,'.',':','-',','
    !byte 157,'*',';',29,27,'=','+','/'
    !byte '1',19,0,'2',' ',0,'Q',3

PrintNumber:
    stx Number
    sta Number+1
    lda #0
    sta Number+2
    sta Number+3
    jmp Decimal
PrintLong:
    ldx #3
CopyLong:
    lda $62,x
    sta Number,x
    dex
    bpl CopyLong
    ; The original BASIC mantissa holds the integer in big-endian order.
    lda Number
    ldx Number+3
    sta Number+3
    stx Number
    lda Number+1
    ldx Number+2
    sta Number+2
    stx Number+1
Decimal:
    lda #0
    sta DigitCount
DecimalDigit:
    lda #0
    ldx #31
Divide:
    asl Number
    rol Number+1
    rol Number+2
    rol Number+3
    rol
    cmp #10
    bcc NoSubtract
    sbc #10
    inc Number
NoSubtract:
    dex
    bpl Divide
    ldx DigitCount
    ora #'0'
    sta Digits,x
    inc DigitCount
    lda Number
    ora Number+1
    ora Number+2
    ora Number+3
    bne DecimalDigit
    ldx DigitCount
PrintDigit:
    dex
    lda Digits,x
    jsr PutChar
    cpx #0
    bne PrintDigit
    rts
Character: !byte 0
Reverse: !byte 0
Row: !byte 0
Ink: !byte 0
LastKey: !byte 0
KeyRow: !byte 0
KeyValue: !byte 0
Number: !fill 4,0
DigitCount: !byte 0
Digits: !fill 10,0
