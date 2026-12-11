; GEOS-style TCBM2SD transfer loops, matching the game client.
ReadBlock:
	lda #$00
	jsr TCBM2SD_SendParams

	lda #0
	sta $FEF3
	sta $FEF0
	sta $FEF2

	tay
ReadBlockLoop:
-	lda $FEF2
	bmi -

	lda $FEF0
	sta (r4),y
	iny
	ldx $FEF1
	lda #$40
	sta $FEF2
	txa
	and #%00000011
	bne ReadBlockLoopEnd

-	lda $FEF2
	bpl -

	lda $FEF0
	sta (r4),y
	iny
	ldx $FEF1
	lda #$00
	sta $FEF2
	txa
	and #%00000011
	bne ReadBlockLoopEnd

	tya
	bne ReadBlockLoop

ReadBlockLoopEnd:
WriteBlockLoopEnd:
-	lda $FEF2
	bpl -
	lda #$00
	sta $FEF0
	lda #$ff
	sta $FEF3
	lda #$40
	sta $FEF2
	rts

WriteBlock:
	lda #$02
	jsr TCBM2SD_SendParams


	lda #$40
	sta $FEF2

	ldy #0
WriteBlockLoop:
	lda (r4),y
	sta $FEF0
	iny
	lda #$00
	sta $FEF2
-	lda $FEF2
	bmi -
	lda $FEF1
	and #%00000011
	bne WriteBlockLoopEnd

	lda (r4),y
	sta $FEF0
	iny
	lda #$40
	sta $FEF2
-	lda $FEF2
	bpl -
	lda $FEF1
	and #%00000011
	bne WriteBlockLoopEnd

	tya
	bne WriteBlockLoop
	beq WriteBlockLoopEnd

TCBM2SD_SendParams:
			sta command+2




TCBM_SendDOSCommand:
			jsr		TCBM_LISTEN
			lda		#$6F
			jsr		TCBM_SECONDARY
			ldy		#0
-	lda		command,y
			jsr		TCBM_SENDBYTE
			iny
			cpy		#<(command_end-command)
			bne		-

TCBM_UNLISTEN:
			lda		#$3F
			!byte $2c

TCBM_LISTEN:
			lda		#$20
			pha
				lda     #$81
				bne     TCBM_Send

TCBM_SECONDARY:
			pha
				lda     #$82
				bne     TCBM_Send

TCBM_SENDBYTE:
			pha
				lda     #$83
TCBM_Send:
				sta TriportA
-	lda TriportC
			bmi -
			pla
			pha
				sta TriportA
				lsr TriportC
-	lda TriportC
			bpl -
				lda #0
				sta TriportA
				lsr TriportC
			pla
			rts


command: !byte $55,$30,0,0,0,1
command_end:
