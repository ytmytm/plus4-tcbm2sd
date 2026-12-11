; Native TED replacements for the SID/IRQ and VIC drawing routines in the
; separately loaded victory program. Its scene sequence and delays stay intact.
* = $8185
    jmp init
    jmp clear
    jmp draw
init:
    sei
    ; The victory pictures use all 25 rows; the game runs in 24-row mode.
    lda #$3b
    sta $ff06
    lda #<irq
    sta $fffe
    lda #>irq
    sta $ffff
    lda #0
    sta $ff15
    sta $ff19
    sta $ff11
    lda #$71
    sta $ff16
    cli
    rts
irq:
    pha
    txa
    pha
    tya
    pha
    cld
    jsr $4c31
    jsr $4cd7
    lda $ff09
    sta $ff09
    pla
    tay
    pla
    tax
    pla
    rti
clear:
    lda #0
    tay
    sta $06
    lda #$58
    sta $07
    ldx #$28
    tya
clear_page:
    sta ($06),y
    iny
    bne clear_page
    inc $07
    dex
    bne clear_page
    rts
; Draw one converted 40-column cell array. $0c points to its source,
; $06 to the TED bitmap, $db to chroma and $dd to luminance.
draw:
    asl
    tay
    lda $816f,y
    sta $0c
    lda $8170,y
    sta $0d
    ldy #0
    lda ($0c),y
    sta width
    iny
    lda ($0c),y
    sta height
    iny
    lda ($0c),y
    sta $db              ; cell index = x + 40*y
    iny
    lda ($0c),y
    tax
    lda #0
    sta $dc
    cpx #0
    beq row_address
add_row:
    clc
    lda $db
    adc #40
    sta $db
    bcc +
    inc $dc
+
    dex
    bne add_row
row_address:
    lda $db
    sta $06
    sta $dd
    lda $dc
    sta $07
    ora #$58
    sta $de
    lda $dc
    ora #$5c
    sta $dc
    ldx #3
shift:
    asl $06
    rol $07
    dex
    bne shift
    lda $07
    ora #$60
    sta $07
    lda #4
    jsr advance_src
row:
    ldx width
    ldy #0
cell:
    sty column
    ldy #7
pixels:
    lda ($0c),y
    sta ($06),y
    dey
    bpl pixels
    ldy #8
    lda ($0c),y
    ldy column
    sta ($db),y
    ldy #9
    lda ($0c),y
    ldy column
    sta ($dd),y
    lda #8
    jsr advance_bitmap
    lda #10
    jsr advance_src
    iny
    dex
    bne cell
    lda #40
    sec
    sbc width
    asl
    asl
    asl
    php                  ; the row stride can exceed a page (40-width)*8
    jsr advance_bitmap
    plp
    bcc +
    inc $07
+
    clc
    lda $db
    adc #40
    sta $db
    sta $dd
    bcc +
    inc $dc
    inc $de
+
    dec height
    bne row
    rts
advance_src:
    clc
    adc $0c
    sta $0c
    bcc +
    inc $0d
+
    rts
advance_bitmap:
    clc
    adc $06
    sta $06
    bcc +
    inc $07
+
    rts
width: !byte 0
height: !byte 0
column: !byte 0
