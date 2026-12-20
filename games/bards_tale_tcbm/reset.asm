; All three images keep the character side at track offset 39.
!if GAME = 1 {
    * = $1800
    !bin "build/1/boot-unpacked.prg",,2
    !fill $2000-*,0
}
!if GAME = 2 {
    * = $1800
    !bin "build/2/boot-unpacked.prg",,2
    !fill $2500-*,0
}
!if GAME = 3 {
    * = $1700
    !bin "bardstale3-d82.prg",,2
    !fill $2500-*,0
}
start:
    sei
    cld
    lda #$ff
    sta $ff0c
    sta $ff0d
    sta direction
    lda #0
    sta $ff15
    sta $ff19
    lda #8
    sta $ff07
    sta $ff14
    lda #$d0
    sta $ff13
    lda #4
    sta $ff12
    ldx #0
-   lda #$71
    sta $0800,x
    sta $0900,x
    sta $0a00,x
    sta $0b00,x
    lda #$20
    sta $0c00,x
    sta $0d00,x
    sta $0e00,x
    sta $0f00,x
    inx
    bne -
    lda #$1b
    sta $ff06
    ldx #39
-   lda question,x
    sta $0c00+40*10,x
    lda warning,x
    sta $0c00+40*12,x
    dex
    bpl -
    jsr release
ask:
    jsr read_y
    beq reset
    lda #$ef
    sta $fd30
    lda #$ff
    sta $ff08
    lda $ff08
    bpl boot
    bmi ask
read_y:
    lda #$f7
    sta $fd30
    lda #$ff
    sta $ff08
    lda $ff08
    and #2
    rts
release:
    jsr read_y
    beq release
    rts
boot:
    lda #$ff
    sta $fd30
!if GAME = 3 {
    jmp check_save
} else {
    jmp $1800
}

reset:
    jsr release
    lda #$0b
    sta $ff06
    lda #>roster
next:
    sta write_load+2
    sta write_load_odd+2
    sta compare+2
    lda #0
    sta write_load+1
    sta write_load_odd+1
    lda #2
    jsr send_params
    jsr write_block
    jsr open_read
    ldy #0
-   jsr receive
compare:
    cmp roster,y
    beq +
    lda #1
    sta failed
+   iny
    bne -
    jsr finish
    lda failed
    bne error
    inc sector
    lda compare+2
    cmp #>(end_data-1)
    beq boot
    clc
    adc #1
    jmp next
error:
    ldx #39
-   lda failure,x
    sta $0c00+40*10,x
    dex
    bpl -
    lda #$1b
    sta $ff06
-   jmp -
failed: !byte 0
sector: !byte 0
!if GAME = 3 {
; Don't pass the N key on to the codewheel question.
check_save:
    lda #$ef
    sta $fd30
    lda #$ff
    sta $ff08
    lda $ff08
    bpl check_save
    lda #$ff
    sta $fd30
    lda #0
    sta sector
    jsr open_read
    jsr receive
    sta $1d9f      ; copied to $c99f by the D82 boot code
    ldy #255
-   jsr receive
    dey
    bne -
    jsr finish
    jmp $1700
sectors:
    !byte 9,2,13,6,17,10,3,14,7
    !byte 0,11,4,15,8,1,12,5,16,9,2,13,6,17,10,3,14
}
address_params:
!if GAME = 3 {
    ldy sector
    ldx #67
    cpy #9
    bcc +
    inx
+   lda sectors,y
}
!if GAME = 1 {
    ldx #40
    lda sector
    cmp #16
    bne +
    ldx #48
    lda #2
+
}
!if GAME = 2 {
    ldx #41
    lda sector
    clc
    adc #1
    cmp #16
    bcc +
    adc #1         ; carry set, skip 16 and 17 to reach bank and shop
+
}
    stx params+3
    sta params+4
    rts
!source "tcbm.asm"
question: !scr "      reset character disk (y/n)?       "
warning:
!if GAME = 1 { !scr "   y erases all saves and shop stock!   " }
!if GAME = 2 { !scr " y clears saves, bank and shop stock!   " }
!if GAME = 3 { !scr "  y erases all saves and stored items!  " }
failure:  !scr "    write error! check disk and reset   "
!align 255,0
roster:
!if GAME = 1 {
    !bin "ateam.bin"
    !fill roster+4096-*,0
}
!if GAME = 2 {
    ; *ATEAM and six characters, then empty slots and Bedder's Bank.
    !bin "ateam2.bin"
    !fill roster+16*256-*,0
}
!if GAME = 3 {
    ; Blocks $10B-$10D (save), $10E-$10F (storage), $110-$117 (roster).
    !fill 6*256,0
    ; Restore the two metadata pages from the C64 Character disk.
    !bin "../bards_tale_tcbm/character-disks/bt3-c64.d64",256,$22300
    !fill 256,0
    !bin "../bards_tale_tcbm/character-disks/bt3-c64.d64",256,$22700
    !fill 256,0
    !bin "roster.bin"
    !fill roster+26*256-*,0
} else {
    ; Garth's shop. Unlimited stock of items 1 to 22.
    !byte 0
    !fill 22,$ff
    !fill 233,0
}
end_data:
