!cpu 6502
r4=$d6
TriportA=$fef0
TriportC=$fef2
*=$a000
EditorStart:
    sei
    cld
    ldx #$ff
    txs
    ; Keep KERNAL workspace for a restart through the loader on the same D82.
    ldx #0
BackupSystem:
    lda $0000,x
    sta $9000,x
    lda $0100,x
    sta $9100,x
    lda $0200,x
    sta $9200,x
    lda $0300,x
    sta $9300,x
    lda $0400,x
    sta $9400,x
    lda $0500,x
    sta $9500,x
    lda $0600,x
    sta $9600,x
    lda $0700,x
    sta $9700,x
    inx
    bne BackupSystem
    jsr TerminalInit
Reload:
    lda #0
    sta Page
ReadCharacter:
    jsr Params
    jsr ReadBlock
    inc Page
    lda Page
    cmp #9
    bne ReadCharacter
EditorReady:
    jsr $1300
    jmp $1012
EditorMenu:
    ldx #$ff
    txs
    jsr $1307
    jmp $1015
EditorSave:
    lda #<SaveQuestion
    ldy #>SaveQuestion
    jsr Print
Confirm:
    jsr GetKey
    cmp #'N'
    beq EditorReady
    cmp #'Y'
    bne Confirm
    lda #0
    sta Page
WriteCharacter:
    jsr Params
    jsr WriteBlock
    inc Page
    lda Page
    cmp #9
    bne WriteCharacter
    ; Read back every byte without overwriting the edited copy.
    lda #0
    sta Page
VerifyPage:
    jsr Params
    lda #$8a
    sta $d7
    jsr ReadBlock
    lda Page
    clc
    adc #$80
    sta VerifySource+2
    ldy #0
VerifyByte:
VerifySource:
    lda $8000,y
    cmp $8a00,y
    bne SaveFailed
    iny
    bne VerifyByte
    inc Page
    lda Page
    cmp #9
    bne VerifyPage
    lda #<Saved
    ldy #>Saved
    jsr Print
    jsr WaitKey
    jmp EditorReady
SaveFailed:
    lda #<ErrorText
    ldy #>ErrorText
    jsr Print
    jsr WaitKey
    jmp EditorReady
Params:
    ldx Page
    lda Tracks,x
    sta command+3
    lda Sectors,x
    sta command+4
    txa
    clc
    adc #$80
    sta $d7
    lda #0
    sta $d6
    rts
EditorKey:
    jsr GetKey
    cmp #'S'
    bne +
    jmp EditorSave
+
    cmp #'O'
    bne +
    jmp $2e7b
+
    cmp #'Q'
    beq QuitQuestion
    cmp #'R'
    beq ReloadQuestion
    ; The original library file import/export shortcuts become a local
    ; library reset, retaining the supplied item browsing and assignment UI.
    cmp #'T'
    beq NoMenuKey
    cmp #'L'
    beq NoMenuKey
    rts
NoMenuKey:
    lda #0
    rts
ReloadQuestion:
    lda #<ReloadText
    ldy #>ReloadText
    jsr Print
ReloadConfirm:
    jsr GetKey
    cmp #'N'
    beq MenuAgain
    cmp #'Y'
    bne ReloadConfirm
    jmp Reload
MenuAgain:
    jmp EditorReady
QuitQuestion:
    lda #<QuitText
    ldy #>QuitText
    jsr Print
QuitConfirm:
    jsr GetKey
    cmp #'N'
    beq MenuAgain
    cmp #'Y'
    bne QuitConfirm
    jmp Restart
WaitKey:
    jsr GetKey
    beq WaitKey
    rts
Restart:
    ldx #RestartEnd-RestartShim-1
CopyRestart:
    lda RestartShim,x
    sta $7000,x
    dex
    bpl CopyRestart
    jmp $7000
RestartShim:
!pseudopc $7000 {
    sei
    ldx #0
RestoreSystem:
    lda $9002,x
    sta $0002,x
    lda $9100,x
    sta $0100,x
    lda $9200,x
    sta $0200,x
    lda $9300,x
    sta $0300,x
    lda $9400,x
    sta $0400,x
    lda $9500,x
    sta $0500,x
    lda $9600,x
    sta $0600,x
    lda $9700,x
    sta $0700,x
    inx
    bne RestoreSystem
    ldx #$ff
    txs
    sta $ff3e
    jsr $ff81
    cli
RetryLoad:
    lda #0
    jsr $ff90
    lda #11
    ldx #<GameName
    ldy #>GameName
    jsr $ffbd
    lda #1
    ldx #8
    ldy #1
    jsr $ffba
    lda #0
    jsr $ffd5
    bcs RetryLoad
    jmp $1010
GameName: !text "DRAGON WARS"
}
RestartEnd:
!if RestartEnd-RestartShim > 128 { !error "Restart copy loop exceeds 128 bytes" }
SaveQuestion: !byte 19,13,13,13,13
    !text "WRITE CURRENT SAVE? Y/N"
    !byte 0
Saved: !byte 19,13,13,13,13
    !text "SAVED AND VERIFIED. PRESS A KEY."
    !byte 0
ErrorText: !byte 19,13,13,13,13
    !text "VERIFY FAILED. EDITS KEPT. PRESS KEY."
    !byte 0
QuitText: !byte 19,13,13,13,13
    !text "RETURN TO LOADER WITHOUT SAVING? Y/N"
    !byte 0
ReloadText: !byte 19,13,13,13,13
    !text "DISCARD EDITS AND RELOAD SAVE? Y/N"
    !byte 0
Page: !byte 0
!source "editor-sectors.asm"
!source "editor-terminal.asm"
!source "editor-transfer.asm"
!if * > $c000 { !error "Editor runtime exceeds RAM below ROM I/O" }
