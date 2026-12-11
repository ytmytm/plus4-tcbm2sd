!cpu 6502
!to "myth-start.prg", cbm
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
  lda #4
  ldx #<name
  ldy #>name
  jsr $ffbd
  lda #0
  jsr $0578
  bcs error
  ldx #$02
restart:
  lda $0200,x
  sta 0,x
  inx
  bne restart
  ldx #$f6
  txs
  lda #$ae
  sta $01f7
  lda #$16
  sta $01f8
  lda #$88
  sta $01f9
  lda #$18
  sta $01fa
  lda #$87
  sta $01fb
  lda #$d7
  sta $01fc
  lda #$8a
  sta $01fd
  lda #$21
  sta $01fe
  lda #$80
  sta $01ff
  lda #$1b
  sta $ff06
  lda #$98
  sta $ff07
  lda #$a2
  sta $ff0a
  lda #$a1
  sta $ff0b
  lda #$c3
  sta $ff12
  lda #$40
  sta $ff13
  lda #$08
  sta $ff14
  lda #$80
  sta $ff15
  lda #$e6
  sta $ff16
  lda #$c6
  sta $ff17
  sta $ff3e
  lda #$26
  pha
  lda #0
  ldx #$8e
  ldy #$16
  plp
  jmp $ffd5
error:
  inc $ff19
  jmp error
name: !text "CORE"
}
  !if *-start_data > $f0 { !error "bootstrap overlaps stack" }
  !fill $100-(*-start_data),0
startup_zp: !bin "myth-zp.bin"
low: !bin "myth-low.bin"
high: !bin "myth-high.bin"
