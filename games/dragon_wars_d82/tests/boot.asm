; Test fixture: mount the D82 through DOS, then LOAD through stock KERNAL/TCBM.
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
mount: !text "CD:GAME.D82"
mount_end:
; Direct core entry for sector/paragraph regressions. The startup/editor
; integration test exercises the public DRAGON WARS entry separately.
name: !text "GAME"
name_end:
