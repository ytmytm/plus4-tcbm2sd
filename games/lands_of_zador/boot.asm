!cpu 6502
!to "boot-hook.bin", plain
*=$4603
    php
    pha
    txa
    pha
    ldx #0
; Keep both pages out of the KERNAL workspace at $07xx during unpacking.
install:
    lda hook,x
    sta $0800,x
    lda hook+$100,x
    sta $0900,x
    inx
    bne install
    lda #$a0
    sta $100d
    lda #$39
    sta $100e
    lda #$78
    sta $100f
    pla
    tax
    pla
    plp
    jmp $100d
hook:
!pseudopc $0800 {
    php
    pha
    txa
    pha
    ldx #loader_end-loader-1
copy:
    lda loader,x
    sta $3fb1,x
    dex
    cpx #$ff
    bne copy
    lda #$20
    sta $4aa5
    lda #$30
    sta $4aa6
    lda #$02
    sta $4aa7
    lda #$4c
    sta $6029
    lda #$6c
    sta $602a
    lda #$60
    sta $602b
    lda #$01
    sta $60e5
    pla
    tax
    pla
    plp
    jmp $100d
loader:
    !bin "load.bin"
loader_end:
}
    !fill $200-(*-hook),0
