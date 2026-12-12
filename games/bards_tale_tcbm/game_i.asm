; Bard's Tale I installs a second loader after its intro. The 1541
; code uses encrypted tables at 17/0 and 17/1 of the startup disk.
* = $78fc
read_overlay:
    ldx $2d
    lda $40c2,x
    sta $ae
    lda #17
    sta track
    lda #0
    sta sector
    jsr table_byte
    pha
    inc sector
    jsr table_byte
    sta sector
    pla
    sta track
    lda #39
    sta disk_offset
read_overlay_sector:
    ; The original loader redirects page $F8 to $04 while streaming.
    ; This also applies when an overlay starting at $E000 crosses $F800.
    lda $75
    cmp #$f8
    bne +
    lda #4
    sta $75
+   jsr open_read
    ldy #0
-   jsr receive
    sta ($74),y
    iny
    bne -
    jsr finish
    inc $75
    dec $ae
    beq game_done
    jsr next_sector
    jmp read_overlay_sector
game_done:
    lda #0
    sta $0c00
    cli
    rts
read_overlay_end:
!if * > $7962 { !error "Overlay reader overlaps original tables" }

* = $7a56
game_transport:
table_byte:
    lda #0
    sta disk_offset
    jsr open_read
    ldy #0
-   jsr receive
    cpy $2d
    bne +
    sta table_value
+   iny
    bne -
    jsr finish
    lda table_value
    eor #$4d
    rts

next_sector:
    ldx #3
-   lda track
    cmp zone_end,x
    bcs +
    dex
    bpl -
+   inc sector
    lda sector
    cmp zone_size,x
    bne +
    inc track
    ldx #0
    lda track
    cmp #18
    bne clear_sector
    ldx #2
clear_sector:
    stx sector
+   rts
zone_end: !byte 1,18,25,31
zone_size: !byte 21,19,18,17

address_params:
    clc
    lda track
    adc disk_offset
    sta params+3
    lda sector
    sta params+4
    rts

track: !byte 0
sector: !byte 0
disk_offset: !byte 0
table_value: !byte 0
!source "tcbm.asm"
utility_position:
    lda $22
    sta track
    lda $23
    sta sector
    lda #39
    sta disk_offset
    rts
game_transport_end:
!if * > $7b95 { !error "Transport overlaps original entry points" }

* = $7bb4
write_party:
    sei
    ldx $2d
    lda $7c37,x
    sta track
    lda $7c3d,x
    sta sector
    lda $7c3a,x
    sta $ae
    lda #39
    sta disk_offset
    lda #$c0
    sta write_load+2
    sta write_load_odd+2
    lda #0
    sta write_load+1
    sta write_load_odd+1
write_party_sector:
    lda #2
    jsr send_params
    jsr write_block
    inc write_load+2
    inc write_load_odd+2
    inc sector
    dec $ae
    bne write_party_sector
    jmp game_done
write_party_end:
!if * > $7c37 { !error "Party writer overlaps original tables" }

; Character utility raw I/O. Original pointer and T/S variables are kept.
* = $b0c1
utility_read:
    jsr utility_position
    jsr open_read
    ldy #0
-   jsr receive
    sta ($0f),y
    iny
    bne -
    jsr finish
    clc
    rts
utility_read_end:
!if * > $b0e1 { !error "Utility reader overlaps writer" }

* = $b0e1
utility_write:
    jsr utility_position
    lda $0f
    sta write_load+1
    sta write_load_odd+1
    lda $10
    sta write_load+2
    sta write_load_odd+2
    lda #2
    jsr send_params
    jsr write_block
    clc
    rts
utility_write_end:
!if * > $b102 { !error "Utility writer overlaps original code" }

* = $b1c7
utility_format:
    rts
utility_format_end:
