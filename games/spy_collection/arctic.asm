!cpu 6502
!to "arctic-patched.prg", cbm
; Original RAM at the last JMP of the unpacker ($0176 -> $c022).
*=$1000
; The initializer copies $d800-$e4ff to $f000-$fcff. Keep the two
; self-modified operands at $fa69 and $fa6e for linked-sector reads.
    !bin "arctic-native.prg", $e263-*, 2
!pseudopc $fa63 {
    jmp transfer
    !fill $fa69-*,0
    !byte 1
    !fill $fa6e-*,0
    !byte 0
transfer:
    lda $fa69
    sta request_track
    lda $fa6e
    sta request_sector
    jmp sector_io
}
; Replace the unused serial and 1551 routines in the same relocated block.
; The game uses RAM above $ff40 when starting a round.
    !bin "arctic-native.prg", $e430-*, *-$1000+2
!pseudopc $fc30 {
    !source "../sector.asm"
    !if * > $fcdf { !error "reader overlaps overlay loader" }
}
    !bin "arctic-native.prg", $e500-*, *-$1000+2
