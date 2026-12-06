; Loaded at $0D00. $1000 is the streaming sector buffer. Native window/text routines remain resident.
        .setcpu "6502"
        .segment "CODE"
.export EmitChar, ReaderKeyCall, ReaderMore, ReaderScreenPage

Reader:
        sta number
        ; Native input assigns $95 to both horizontal TED cursor keys.
        ; Give the left matrix key its own code for this reader session.
        lda $4ca6
        pha
        lda #$88
        sta $4ca6
        ; The outer input dialog has already installed these parameters.
        ldx #14
:
        lda $6b,x
        sta saved_input,x
        dex
        bpl :-

        lda #4                  ; low-byte index, after the 1 KiB overlay
        sta page
        lda #0
        sta page+1
        sta offset
        sta ReaderScreenPage
        jsr ReadPage
        ldx number
        lda $1000,x
        sta text_page
        inc page
        jsr ReadPage
        ldx number
        lda $1000,x
        sta page+1
        sta start_page+1
        lda text_page
        sta page
        sta start_page
        jsr ReadPage

        ; Defer the world redraw until the native VM pages are back.
        lda #0
        sta $66
        ldx #<bounds
        ldy #>bounds
        jsr $3bfa
RenderPage:
        jsr $2704
        jsr Header
NextChar:
        ldx offset
        lda $1000,x
        cmp #2
        bcc FinishPage
EmitChar:
        jsr $2686
        jsr Advance
        jmp NextChar

FinishPage:
        sta ReaderMore          ; zero = last page, one = another page follows
        jsr Footer
ReadKey:
ReaderKeyCall:
        jsr $4d41
        bpl ReadKey
        cmp #$8d
        beq DoneKey
        cmp #$a0
        beq DoneKey
        cmp #$88
        beq Previous
        cmp #$95
        beq Forward
        ora #$20                ; accept shifted J/L as well
        cmp #$eb
        beq DoneKey
        cmp #$ea
        beq Previous
        cmp #$ec
        bne ReadKey
        jmp Forward
DoneKey:
        jmp Done
Forward:
        lda ReaderMore
        beq ReadKey             ; right at the end stays on the last page
        inc ReaderScreenPage
        jsr Advance             ; skip the page delimiter
        jmp RenderPage

Previous:
        lda ReaderScreenPage
        beq ReadKey             ; left at the beginning stays on the first page
        dec ReaderScreenPage
        lda ReaderScreenPage
        sta skip_pages
        lda start_page
        sta page
        lda start_page+1
        sta page+1
        lda #0
        sta offset
        jsr ReadPage
        ; Rescan delimiters instead of retaining a bounded page-history array.
Scan:
        lda skip_pages
        bne :+
        jmp RenderPage
:
        ldx offset
        lda $1000,x
        cmp #1
        bne :+
        dec skip_pages
:
        jsr Advance
        jmp Scan

Done:
        pla
        sta $4ca6
        ldx #14
:
        lda saved_input,x
        sta $6b,x
        dex
        bpl :-
        lda #0
        sta $da                 ; continuation is handled by the resident input hook
        rts

Advance:
        inc offset
        bne :+
        inc page
        bne @read
        inc page+1
@read:
        jsr ReadPage
:
        rts

ReadPage:
        lda #0
        sta $d6
        lda #$10
        sta $d7
        lda #1
        sta $d5
        lda #5
        sta $f5df
        lda page
        sta $d8
        lda page+1
        sta $d9
        jmp $ff9f

Header:
        ldy #0
:
        lda heading,y
        beq :+
        jsr $25b8
        iny
        bne :-
:
        ldx number
        ldy #0
        jsr $487c
        lda #$a0
        jsr $25b8
        lda #$af
        jsr $25b8
        lda #$a0
        jsr $25b8
        lda ReaderScreenPage
        clc
        adc #1
        tax
        ldy #0
        jsr $487c
        jsr $25d9
        lda #$8d
        jsr $2686
        lda #$8d
        jmp $2686

Footer:
        lda $62
        sta $1b
        lda $65
        sec
        sbc #8
        sta $1d
        jsr $25d9
        ldy #0
:
        lda footer,y
        beq :+
        ora #$80
        jsr $25b8
        iny
        bne :-
:
        jmp $25d9

bounds: .byte 1,8,39,184
heading:
        .byte 'P'|$80,'a'|$80,'r'|$80,'a'|$80,'g'|$80
        .byte 'r'|$80,'a'|$80,'p'|$80,'h'|$80,$a0,0
footer: .asciiz "J/LEFT L/RIGHT K:BACK"
number: .byte 0
offset: .byte 0
page:   .word 0
start_page: .word 0
ReaderScreenPage: .byte 0
skip_pages: .byte 0
text_page: .byte 0
ReaderMore: .byte 0
saved_input: .res 15
