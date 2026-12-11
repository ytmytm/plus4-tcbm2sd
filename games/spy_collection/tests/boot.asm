; Mount the test D80 through DOS and load the public game file through KERNAL.
!cpu 6502
*=$0800
    lda #mount_end-mount
    ldx #<mount
    ldy #>mount
    jsr $ffbd
    lda #15
    ldx #8
    ldy #15
    jsr $ffba
    jsr $ffc0
    lda #15
    jsr $ffc3
    lda #name_end-name
    ldx #<name
    ldy #>name
    jsr $ffbd
    lda #1
    ldx #8
    ldy #1
    jsr $ffba
    lda #0
    jsr $ffd5
    bcs fail
    lda #$a5
    sta $06f0
finished:
    jmp finished
fail:
    sta $06f1
    lda #$ff
    sta $06f0
    jmp finished
mount: !text "CD:GAME.D80"
mount_end:
name: !text "SPY COLLECTION"
name_end:
