; GEOS 3.53 Plus/4 high KERNAL. Preserve the original EnterDeskTop.
.setcpu "6502"
.include "jumptab.inc"

.segment "LOADADDR"
    .word $bf40
.code
    .incbin "bin/geoskernal.bf40-fcff.prg", 2, $ced8-$bf40

; $CEC1 has already set up the stack, checked ToBASIC and called FirstInit.
; EnterDeskTop clears the screen itself and loads DESK TOP from the active drive.
.segment "WARM"
    jmp EnterDeskTop

.segment "SPARE"
    .res $cf7a-$cedb, 0

.segment "REST"
    .incbin "bin/geoskernal.bf40-fcff.prg", 2+$cf7a-$bf40
