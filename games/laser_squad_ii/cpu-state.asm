  ldx #$ff
  txs
  lda #$3b
  sta $ff06
  lda #$08
  sta $ff07
  lda #$a2
  sta $ff0a
  lda #$cc
  sta $ff0b
  lda #$cb
  sta $ff12
  lda #$d0
  sta $ff13
  sta $ff14
  ldx #4
palette:
  lda colors,x
  sta $ff15,x
  dex
  bpl palette
  sta $ff3f
  jmp $9200
colors: !byte $80,$db,$f5,$f7,$80
