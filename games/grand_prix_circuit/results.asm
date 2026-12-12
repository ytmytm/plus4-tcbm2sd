!cpu 6502
!to "results.bin", plain
; I unpacks $ac00..$f9f4 before entering $b000. Install the changes
; before the score tables and display reuse the tail of the buffer.
*=$f9f5
    ldx #0
install:
    lda driver,x
    sta $f54a,x
    lda score_code,x
    sta $f45e,x
    inx
    cpx #score_size
    bne install
-   lda driver,x
    sta $f54a,x
    inx
    bne -
-   lda driver+$100,x
    sta $f64a,x
    inx
    cpx #score_code-driver-$100
    bne -
    ; Redirect W after its native depacker has finished.
    lda #$4c
    sta $f45b
    lda #<prepare_menu
    sta $f45c
    lda #>prepare_menu
    sta $f45d
    ; The two SAVE calls are copied from $f300 to $0600.
    ldx #5
-   lda call_save,x
    sta $f32b,x
    sta $f365,x
    dex
    bpl -
    lda #$78
    sta $f32a
    ; The car graphic loader at $b138 calls the ROM directly.
    lda #1
    sta $b146
    jmp $b000
call_save:
    sta $ff3f
    jsr save
driver:
    !bin "load.bin",,2
    !fill $12e-(*-driver),0
; W's depacker jumps here before relocating $9800..$b3ff to $e000.
!pseudopc $f678 {
return_menu:
    ldx #0
-   lda $f54a,x
    sta $ae4a,x
    inx
    bne -
    ldx #$2d
-   lda $f64a,x
    sta $af4a,x
    dex
    bpl -
    lda irq
    sta $0314
    lda irq+1
    sta $0315
    jmp $77e4
prepare_menu:
    lda #<return_menu
    sta $1121
    lda #>return_menu
    sta $1122
    jmp $101d
irq: !bin "load.bin",2
names: !text "ACQXVNDMR"
tracks: !bin "records.bin",9
sectors: !bin "records.bin",9,9
request: !byte $55,$30,2,0,0,1
    !if * > $f6d9 { !error "overlaps ROM helper" }
}
score_code:
!pseudopc $f45e {
; Pi1551 rejects @:name,S for an existing file. Update the original
; one-sector PRG in place, keeping its link, length and load address.
save:
    lda $060b
    ldx #8
-   cmp names,x
    beq found
    dex
    bpl -
    rts
found:
    lda tracks,x
    sta request+3
    lda sectors,x
    sta request+4
    lda #0
    sta $f9fc
    sta $f9fe
    ; End the sector with a non-command padding byte distinct from idle DIO.
    lda #1
    sta $fafb
    lda #$fb
    sta $f9fd
    lda #$fa
    sta $f9ff
    lda #$20
    ldx #$81
    jsr send
    lda #$6f
    ldx #$82
    jsr send
    ldy #0
-   lda request,y
    ldx #$83
    jsr send
    iny
    cpy #6
    bne -
    lda #$3f
    ldx #$81
    jsr send
    ldy #0
pair:
    lda $f9fc,y
    sta $fef0
    lda #0
    sta $fef2
-   bit $fef2
    bmi -
    iny
    lda $f9fc,y
    sta $fef0
    lda #$40
    sta $fef2
-   bit $fef2
    bpl -
    iny
    bne pair
    ; Older Pi1551 builds acknowledge the last byte before SD sync.
    ; Newer builds hold EOI until DIO changes. Release DIO and wait for
    ; idle status before the KERNAL starts the next command for W.
    sty $fef0
    lda #3
-   bit $fef1
    bne -
    rts
send:
    stx $fef0
-   bit $fef2
    bmi -
    sta $fef0
    lsr $fef2
-   bit $fef2
    bpl -
    ldx #0
    stx $fef0
    lsr $fef2
    rts
score_size = *-save
    !if * > $f500 { !error "score code overlaps disk driver" }
}
    !if * > $fd00 { !error "results patch exceeds RAM" }
