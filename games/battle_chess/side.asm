!cpu 6502
!to "side.bin", plain

* = $7ea8
    lda #0
    beq select_side
    !fill $7eaf-*, $ea
; Original entry for side B.
    lda #39
select_side:
    sta $244d
    rts
