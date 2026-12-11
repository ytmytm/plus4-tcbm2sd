; Shared Plus/4 loader. U0 handshakes follow Dragon Wars (D82).
; A = command, X = logical sector, Y = logical track.
* = $fb00
entry:
    sei
    cmp #0
    bne command
    stx read_store+1
    sty read_store+2
    stx write_load+1
    stx write_load_odd+1
    sty write_load+2
    sty write_load_odd+2
ok:
    lda #0
    clc
    rts
command:
    cmp #$f0
    beq ok
    cmp #$70
    beq ok
    stx sector
    sty track
    cmp #$80
    beq read
    cmp #$90
    beq write
    sta stream_command
    jmp stream

read:
    jsr open_read
    ldy #0
read_loop:
    jsr receive
read_store:
    sta $ffff,y
    iny
    bne read_loop
    jsr finish
    jmp ok

write:
    lda #2
    jsr send_params
    jsr write_block
    jmp ok

stream:
    ; Boot calls the original loader with $13/$17 after drive startup had
    ; already selected the first linked stream.
!if GAME = 1 {
    cmp #$13
} else {
    cmp #$17
}
    bne start_stream
    ldx #BOOT_TRACK
    stx track
    ldx #BOOT_SECTOR
    stx sector
start_stream:
    jsr open_read
    jsr link
    jsr receive
    eor #$ea
    sta target+1
    sta start_address
    jsr receive
    eor #$ea
    sta target+2
    sta start_address+1
    ldy #4
    bne adjust_target
next_stream:
    jsr open_read
    jsr link
    ldy #2
adjust_target:
    ; Index by the byte position in the physical sector. Back up
    ; the destination by the two link bytes and optional load address.
    tya
    eor #$ff
    sec
    adc target+1
    sta target+1
    bcs copy_stream
    dec target+2
copy_stream:
    jsr receive
    cpy limit
    beq discard
    eor #$ea
target:
    sta $ffff,y
    iny
    bne copy_stream
    lda track
    beq end_stream
    inc target+2
    jsr finish
    jmp next_stream
discard:
    iny
    beq end_stream
    jsr receive
    jmp discard
end_stream:
    jsr finish
    lda stream_command
    lsr
    bcs +
    jmp ok
+   jmp (start_address)

link:
    jsr receive
    sta track
    jsr receive
    sta sector
    ldx track
    beq last_link
!if GAME = 2 {
    ; Destiny Knight also uses track >= $28 to terminate a stream.
    cpx #$28
    bcc normal_link
    ldx #0
    stx track
    beq last_link
normal_link:
}
    lda #0
    beq set_limit
last_link:
    clc
    adc #2
set_limit:
    sta limit
    rts

address_params:
    ldx side
    lda track
    clc
    adc side_offsets,x
    sta params+3
    lda sector
    sta params+4
    rts

!source "tcbm.asm"

side_offsets: !byte 0,39,77,112
side: !byte 0
track: !byte 0
sector: !byte 0
limit: !byte 0
stream_command: !byte 0
start_address: !word 0
!if GAME = 2 {
select_id:
    sta $63b5
    cmp #3
    bne exact_id
    ldx side
    cpx #2
    bcs selected
    ldx #2
    stx side
selected:
    rts
exact_id:
    and #3
    tax
    inx
    stx side
    rts

select_overlay:
    lda $641a,x
    bne +
    sta side
+   rts
}
!if * > $fd00 { !error "Loader exceeds \$FB00-\$FCFF" }
