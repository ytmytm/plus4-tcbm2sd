!cpu 6502
*=$1001
!word basic_end
!word 10
!byte $9e
!text "4112"
!byte 0
basic_end: !word 0
*=$1010
Start:
    ; Restore the text screen and white ink after the editor's custom terminal.
    lda #$08
    sta $ff14
    lda #$71
    sta $053b
    lda #0
    sta $ff19
    sta $ff15
    lda #<Text
    ldx #>Text
    jsr Print
    lda #$ff
    sta $ff0c
    sta $ff0d
MenuKey:
    jsr $ffe4
    cmp #'S'
    beq Game
    cmp #'E'
    beq Editor
    jmp MenuKey
Game:
    ldx #3
GameNameCopy:
    lda GameName,x
    sta Shim+(Name-$7000),x
    dex
    bpl GameNameCopy
    bmi Load
Editor:
    ldx #3
EditorNameCopy:
    lda EditorName,x
    sta Shim+(Name-$7000),x
    dex
    bpl EditorNameCopy
Load:
    ldx #ShimEnd-Shim-1
Copy:
    lda Shim,x
    sta $7000,x
    dex
    bpl Copy
    jmp $7000
Print:
    sta Message+1
    stx Message+2
Message:
    lda $ffff
    beq Printed
    jsr $ffd2
    inc Message+1
    bne Message
    inc Message+2
    bne Message
Printed: rts
Shim:
!pseudopc $7000 {
Retry:
    lda $ff06
    and #$ef
    sta $ff06
    lda #0
    jsr $ff90
    lda #NameEnd-Name
    ldx #<Name
    ldy #>Name
    jsr $ffbd
    lda #1
    ldx #8
    ldy #1
    jsr $ffba
    lda #0
    jsr $ffd5
    bcs Error
    jmp $100d
Error:
    lda $ff06
    ora #$10
    sta $ff06
    lda #'?'
    jsr $ffd2
Wait: jsr $ffe4
    cmp #$20
    bne Wait
    jmp Retry
Name: !text "GAME"
NameEnd:
}
ShimEnd:
!if ShimEnd-Shim > 128 { !error "Loader copy loop exceeds 128 bytes" }
GameName: !text "GAME"
EditorName: !text "EDIT"
Text:
    !byte 147,142
    !text "               DRAGON WARS"
    !byte 13
    !text "              -------------"
    !byte 13,13,13,13
    !text "  REPACKAGED FOR PLUS/4 BY YTM/ELYSIUM"
    !byte 13,13,13
    !text "       (S) START THE GAME"
    !byte 13,13
    !text "       (E) EDIT CURRENT SAVE"
    !byte 13,0
