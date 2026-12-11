!cpu 6502
!to "laser-squad.prg", cbm
*=$1001
  !word end
  !word 10
  !byte $9e
  !text "4109"
  !byte 0
end:
  !word 0
  sei
  ldx #0
; Keep the zero-page capture above the bootstrap and preserve display RAM.
copy_low:
  !for page, 0, 12 {
    lda low+page*$100,x
    sta $0300+page*$100,x
  }
  lda startup_zp,x
  sta $0200,x
  lda start_data,x
  sta $0100,x
  inx
  bne copy_low
  ldx #$bf
copy_high:
  lda high,x
  sta $ff40,x
  dex
  cpx #$ff
  bne copy_high
  jmp $0100
start_data:
!pseudopc $0100 {
  lda #0
  sta $ff0a
  lda #$0b
  sta $ff06
  lda #1
  ldx #8
  ldy #1
  jsr $ffba
  lda #1
  ldx #<name
  ldy #>name
  jsr $ffbd
  lda #0
  jsr $0700
  bcs error
  ldx #$02
restart:
  lda $0200,x
  sta 0,x
  inx
  bne restart
  !source "cpu-state.asm"
error:
  inc $ff19
  jmp error
name: !text "B"
}
  !if *-start_data > $c0 { !error "bootstrap overlaps the stack" }
  !fill $100-(*-start_data),0
startup_zp: !bin "startup-zp.bin"
low:
  !bin "startup-low.bin"

high: !bin "startup-high.bin"
