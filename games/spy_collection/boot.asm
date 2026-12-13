!cpu 6502
!to "spy-collection.prg", cbm
*=$1001
    !word end
    !word 10
    !byte $9e
    !text "4109"
    !byte 0
end:
    !word 0
    sei
    sta $ff3f
    lda #$51
    sta $ff20
    lda #$38
    sta $0264
    ldx #0
copy:
    lda packed,x
    sta $f600,x
    lda low,x
    sta $0400,x
    lda low+$100,x
    sta $0500,x
    inx
    bne copy
    ldx #0
copy_menu:
    lda menu_high,x
    sta $f900,x
    lda menu_high+$100,x
    sta $fa00,x
    lda menu_high+$200,x
    sta $fb00,x
    lda menu_high+$300,x
    sta $fc00,x
    inx
    bne copy_menu
    ldx #$bf
copy_top:
    lda top,x
    sta $ff40,x
    dex
    cpx #$ff
    bne copy_top
    ldx #engine_end-load_game-1
copy_engine:
    lda engine,x
    sta $0600,x
    dex
    cpx #$ff
    bne copy_engine
    jmp start_menu

low: !bin "selector.bin", $200
menu_high: !bin "selector.bin", $400, $ee00
top: !bin "selector.bin", $c0, $f200
packed:
!pseudopc $f600 {
; The bootstrap reads a normal linked-sector stream into the selector's
; load address. Leave the game transfer routine below $0700 because the
; selector copies its last animation over $de00-$f8ff.
start_menu:
    lda #<start_sector
    sta $fb82
    lda #>start_sector
    sta $fb83
    lda #40
    sta request_track
    lda #0
    sta request_sector
    jsr sector_io
    bcs load_error
    lda $f902
    sta $42
    lda $f903
    sta $43
    ldx #4
    bne copy_sector
next_sector:
    sta request_track
    lda $f901
    sta request_sector
    jsr sector_io
    bcs load_error
    ldx #2
copy_sector:
    ldy #0
    lda $f900
    bne copy_byte
    ldy $f901
    iny
    sty $44
    ldy #0
copy_byte:
    lda $f900,x
    sta ($42),y
    inx
    iny
    lda $f900
    bne more_bytes
    cpx $44
    bne copy_byte
    lda #<load_game
    sta $7f70
    lda #>load_game
    sta $7f71
    ; Continue at the native screen setup after the Bag loading message.
    lda #$f5
    sta $7f7b
    sta $7f7c
    jmp $4bbe
more_bytes:
    cpx #0
    bne copy_byte
    tya
    clc
    adc $42
    sta $42
    bcc follow_link
    inc $43
follow_link:
    lda $f900
    bne next_sector
load_error:
    inc $ff19
    jmp load_error
    !fill $f700-*, 0
}

engine:
!pseudopc $0600 {
; The native game initializer takes over with interrupts disabled.
load_game:
    sei
    lda $fb01
    cmp #9
    bne original
    ; Arctic Antics uses a second disk loader after unpacking.
    lda #50
    sta $fb01
    lda #0
    sta $fb03
    lda #$0d
    sta $0204
original:
    jmp $fb00

start_sector:
    lda $fb67
    sta request_track
    lda $fb6c
    sta request_sector
    !source "../sector.asm"
engine_end:
    !if * > $06f0 { !error "sector reader overlaps the test workspace" }
}
