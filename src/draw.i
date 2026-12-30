; ===========================================================================
;  Zeichnen: BOBs (Blitter), Sprites + Rollen (Copper), Schnee, HUD
; ===========================================================================
DrawAll:	bsr	ShakeCam
		move.w	CurBuf,d0
		add.w	d0,d0
		lea	BufMode,a0
		add.w	d0,a0
		move.w	Mode,d1
		addq.w	#1,d1
		cmp.w	(a0),d1
		beq.s	.same
		move.w	d1,(a0)			; Moduswechsel: Puffer komplett neu
		bsr	ClearPF
		bsr	ModePatch
		tst.w	Mode
		bne.s	.same
		bsr	DrawTitle
		bsr	DrawMenu
.same		bsr	EraseSnow
		bsr	ResetClr
		tst.w	Mode
		bne.s	.fight
		bsr	Scroller
		tst.w	MenuDirty
		beq.s	.nomenu
		subq.w	#1,MenuDirty
		bsr	DrawMenu
.nomenu		bra.s	.figs
.fight		bsr	DrawText
.figs		PP	7
		move.w	#$8400,$96(a6)		; BLTPRI: CPU wartet ohnehin nur, Blitter bekommt den Bus
		lea	Fighter1,a5
		lea	Fighter2,a4
		tst.w	Front			; Angreifer steht vorn
		bne.s	.o
		exg	a4,a5
.o		move.l	a4,-(sp)		; a5 = hinten, a4 = vorn
		moveq	#0,d7			; hinten: reine Kopie (2 Kanaele) genuegt
		bsr	DrawFighter
		moveq	#4,d6
		bsr	SetSprites
		move.l	(sp)+,a5
		moveq	#1,d7
		bsr	DrawFighter
		moveq	#0,d6
		bsr	SetSprites
		PP	5
		bsr	DrawProj
		bsr	DrawSparks
		move.w	#$0400,$96(a6)
		PP	6
		rts

ShakeCam:	move.w	CamX,d0
		tst.w	Shake
		beq.s	.n
		subq.w	#1,Shake
		moveq	#3,d1
		btst	#0,Shake+1
		beq.s	.p
		neg.w	d1
.p		add.w	d1,d0
		bpl.s	.q
		moveq	#0,d0
.q		cmp.w	#CAMMAX,d0
		ble.s	.n
		move.w	#CAMMAX,d0
.n		move.w	d0,CamDraw
		rts

ClearPF:	bsr	BlitSafe
		move.l	#$01000000,$40(a6)
		move.w	#0,$66(a6)
		move.l	CurPF,$54(a6)
		move.w	#(480<<6)|28,$58(a6)
		moveq	#0,d0
		move.w	CurBuf,d0
		add.w	d0,d0
		lea	TextOn,a0
		clr.w	0(a0,d0.w)
		bra	BlitWait

; Kopfporträts nur im Kampf, Rasterfarbe zuruecksetzen
ModePatch:	move.l	CurCop,a0
		lea	por_offs,a1
		lea	CopTempl,a3
		moveq	#7,d1
.p		move.w	(a1)+,d2
		move.w	0(a3,d2.w),d3
		move.w	4(a3,d2.w),d4
		tst.w	Mode
		bne.s	.s
		move.w	#NULLSPR>>16,d3
		move.w	#NULLSPR&$ffff,d4
.s		move.w	d3,0(a0,d2.w)
		move.w	d4,4(a0,d2.w)
		dbf	d1,.p
		lea	rast_offs,a1
		moveq	#59,d1
.r		move.w	(a1)+,d2
		move.w	#$78b,0(a0,d2.w)
		dbf	d1,.r
		rts

ResetClr:	clr.w	ClrIdx
		move.l	CurCop,a0
		lea	clr_offs,a1
		moveq	#NCLR-1,d0
.l		move.w	(a1)+,d1
		lea	0(a0,d1.w),a2
		move.w	#NULLSMP>>16,(a2)
		move.w	#NULLSMP&$ffff,4(a2)
		clr.w	8(a2)
		move.w	#$41,12(a2)
		dbf	d0,.l
		rts

; ---------------------------------------------------------------------------
; a0 = Daten (Maske, 3 Planes), d0 = x, d1 = Zeile, d2 = Worte, d3 = Hoehe
; d7 = 0 Kopie A->D, 1 Cookie-Cut A,B,C->D
; ---------------------------------------------------------------------------
DrawBob:	move.w	d2,d4
		mulu	d3,d4
		add.w	d4,d4			; Bytes je Plane
		move.l	a0,a1
		lea	0(a0,d4.w),a2
		sub.w	#32,d1
		bpl.s	.top
		add.w	d1,d3			; oben abschneiden
		ble	.x
		neg.w	d1
		mulu	d2,d1
		add.w	d1,d1
		add.w	d1,a1
		add.w	d1,a2
		moveq	#0,d1
.top		move.w	d1,d5
		add.w	d3,d5
		sub.w	#160,d5
		ble.s	.bot
		sub.w	d5,d3
		ble	.x
.bot		add.w	#64,d0
		bmi	.x
		move.w	d2,d5
		lsl.w	#4,d5
		add.w	d0,d5
		cmp.w	#448-16,d5
		bgt	.x
		add.w	d1,d1
		lea	RowTab,a3
		move.w	0(a3,d1.w),d5
		move.w	d0,d1
		lsr.w	#4,d1
		add.w	d1,d1
		add.w	d1,d5
		move.l	CurPF,a3
		add.w	d5,a3
		and.w	#15,d0
		ror.w	#4,d0			; Schiebewert
		addq.w	#1,d2
		move.w	d3,d6
		lsl.w	#6,d6
		or.w	d2,d6			; BLTSIZE
		add.w	d2,d2
		; --- Loeschauftrag fuer den Copper merken
		move.w	ClrIdx,d1
		cmp.w	#NCLR,d1
		bge.s	.noclr
		addq.w	#1,ClrIdx
		add.w	d1,d1
		lea	clr_offs,a0
		move.w	0(a0,d1.w),d1
		move.l	CurCop,a0
		add.w	d1,a0
		move.l	a3,d1
		move.w	d1,4(a0)
		swap	d1
		move.w	d1,(a0)
		moveq	#PFW,d1
		sub.w	d2,d1
		move.w	d1,8(a0)
		move.w	d3,d1
		add.w	d1,d1
		add.w	d3,d1
		lsl.w	#6,d1
		move.w	d2,d5
		lsr.w	#1,d5
		or.w	d5,d1
		move.w	d1,12(a0)
.noclr		move.l	a3,d1			; reicht die Figur in die Einblendung?
		sub.l	CurPF,d1
		cmp.l	#(TEXTROW+36)*PFROW,d1
		bge.s	.nohit
		lea	TextHit,a0
		move.w	CurBuf,d1
		add.w	d1,d1
		move.w	#1,0(a0,d1.w)
.nohit		move.w	#PFROW,d1
		sub.w	d2,d1			; Ziel-Modulo
		moveq	#2,d5
		tst.w	d7
		beq.s	.copy
.cookie		move.w	d0,d2
		or.w	#$0fca,d2
.cl		move.w	d0,-(sp)
		bsr	BlitSafe
		move.w	(sp)+,d0
		move.w	d2,$40(a6)
		move.w	d0,$42(a6)
		move.l	#$ffff0000,$44(a6)
		move.w	d1,$60(a6)
		move.w	#-2,$62(a6)
		move.w	#-2,$64(a6)
		move.w	d1,$66(a6)
		move.l	a1,$50(a6)
		move.l	a2,$4c(a6)
		move.l	a3,$48(a6)
		move.l	a3,$54(a6)
		move.w	d6,$58(a6)
		add.w	d4,a2
		lea	PFW(a3),a3
		dbf	d5,.cl
.x		rts
.copy		move.w	d0,d2
		or.w	#$09f0,d2
.pl		bsr	BlitSafe
		move.w	d2,$40(a6)
		move.w	#0,$42(a6)
		move.l	#$ffff0000,$44(a6)
		move.w	#-2,$64(a6)
		move.w	d1,$66(a6)
		move.l	a2,$50(a6)
		move.l	a3,$54(a6)
		move.w	d6,$58(a6)
		add.w	d4,a2
		lea	PFW(a3),a3
		dbf	d5,.pl
		rts

; Text/Logo ohne Maske: a0 = 3 Planes, d0 = x, d1 = Puffer-Zeile, d2 = Worte, d3 = Hoehe
CopyPic:	move.w	d2,d4
		mulu	d3,d4
		add.w	d4,d4
		move.l	a0,a2
		add.w	#64,d0
		bsr	PicDest
		moveq	#2,d5
.pl		bsr	BlitSafe
		move.w	d2,$40(a6)
		move.w	#0,$42(a6)
		move.l	#$ffff0000,$44(a6)
		move.w	#-2,$64(a6)
		move.w	d1,$66(a6)
		move.l	a2,$50(a6)
		move.l	a3,$54(a6)
		move.w	d6,$58(a6)
		add.w	d4,a2
		lea	PFW(a3),a3
		dbf	d5,.pl
		rts
PicDest:	add.w	d1,d1
		lea	RowTab,a3
		move.w	0(a3,d1.w),d5
		move.w	d0,d1
		lsr.w	#4,d1
		add.w	d1,d1
		add.w	d1,d5
		move.l	CurPF,a3
		add.w	d5,a3
		and.w	#15,d0
		ror.w	#4,d0
		addq.w	#1,d2
		move.w	d3,d6
		lsl.w	#6,d6
		or.w	d2,d6
		move.w	#PFROW,d1
		sub.w	d2,d1
		sub.w	d2,d1
		move.w	d0,d2
		or.w	#$09f0,d2
		rts

; ---------------------------------------------------------------------------
; Bildheader suchen; Bilder aus dem Fast-RAM in den Chip-Cache holen
FetchFrame:	move.w	f_char(a5),d0
		add.w	d0,d0
		add.w	f_face(a5),d0
		mulu	#NFR,d0
		add.w	f_frame(a5),d0
		mulu	#24,d0
		lea	Frames,a0
		add.l	d0,a0
		move.l	16(a0),a1
		cmp.l	#$80000,a1
		bcs	.set
		lea	f_ck(a5),a2		; schon im Cache?
		moveq	#0,d1
		cmp.l	(a2)+,a0
		beq.s	.have
		moveq	#1,d1
		cmp.l	(a2)+,a0
		beq.s	.have
		moveq	#2,d1
		cmp.l	(a2),a0
		beq.s	.have
		moveq	#0,d3			; ab diesem Block fehlt noch etwas
		cmp.l	f_pfh(a5),a0		; Vorabruf angefangen? dann nur den Rest
		bne.s	.fresh
		move.w	f_pfslot(a5),d1
		move.w	f_pfpos(a5),d3
		bra.s	.copy
.fresh		move.w	f_clast(a5),d1		; Platz, den das naechste Bild nicht braucht
		addq.w	#1,d1
		cmp.w	#3,d1
		blt.s	.copy
		moveq	#0,d1
.copy		move.w	22(a0),d0		; grosse Kopien nie vor den Blits: der
		lsr.w	#5,d0			; Kaempfer zeigt sonst 1/50 s laenger das alte Bild
		sub.w	d3,d0
		cmp.w	#40,d0
		blt.s	.small
		tst.l	f_hdr(a5)
		beq.s	.small
		move.l	a0,f_want(a5)		; Prefetch erledigt das am Bildende
		move.w	f_clast(a5),f_cprev(a5)
		rts
.small		clr.l	f_pfh(a5)
		move.w	d1,d2
		lsl.w	#2,d2
		move.l	a0,f_ck(a5,d2.w)
		move.l	f_cadr(a5,d2.w),a2
		move.w	22(a0),d0
		lsr.w	#5,d0
		sub.w	d3,d0
		bmi.s	.have
		bsr.s	CopyBlocks
.have		move.w	f_clast(a5),f_cprev(a5)
		move.w	d1,f_clast(a5)
		lsl.w	#2,d1
		move.l	f_cadr(a5,d1.w),a1
.set		move.l	a1,f_dat(a5)
		move.l	a0,f_hdr(a5)
		rts

; a1 -> a2, ab Block d3, d0+1 Bloecke zu 32 Bytes
CopyBlocks:	movem.l	d1/a0/a3-a5,-(sp)
		ext.l	d3
		lsl.l	#5,d3
		add.l	d3,a1
		add.l	d3,a2
.cp		movem.l	(a1)+,d1-d7/a3
		movem.l	d1-d7/a3,(a2)
		lea	32(a2),a2
		dbf	d0,.cp
		movem.l	(sp)+,d1/a0/a3-a5
		rts

; Naechstes Animationsbild schon einmal in Haeppchen in den freien Platz holen
PFBLOCKS	equ	40
Prefetch:	move.l	f_want(a5),d0
		beq.s	.nowant
		cmp.l	f_pfh(a5),d0
		beq.s	.wgo
		move.l	d0,a0			; dringend: Vorabruf umlenken
		bsr	.start
.wgo		bsr	Beam
		move.w	#255,d4
		move.w	VbiCnt,d1
		cmp.w	LoopVbi,d1
		beq	.go
		cmp.w	#BLTDONE_LINE-100,d0
		blt	.go
		moveq	#PFBLOCKS,d4
		cmp.w	#BLTDONE_LINE-45,d0
		blt	.go
		rts
.nowant		moveq	#PFBLOCKS,d4
		bsr	Beam
		move.w	VbiCnt,d1
		cmp.w	LoopVbi,d1
		beq.s	.time			; noch vor Zeile 0: reichlich Zeit
		cmp.w	#BLTDONE_LINE-80,d0
		bgt	.x
.time		move.l	f_pfh(a5),d0
		bne	.go
		move.l	f_anim(a5),a0
.peek		moveq	#0,d0
		move.b	(a0)+,d0
		cmp.b	#$fe,d0
		bne.s	.n
		addq.l	#1,a0
		bra.s	.peek
.n		cmp.b	#$ff,d0
		bne.s	.fr
		tst.b	(a0)
		beq.s	.lp
		cmp.b	#2,(a0)
		bne	.x
		lea	A_Idle,a0		; danach folgt die Grundstellung
		bra.s	.l2
.lp		move.l	f_astart(a5),a0
.l2		move.b	(a0),d0
.fr		move.w	d0,d2
		move.w	f_char(a5),d0
		add.w	d0,d0
		add.w	f_face(a5),d0
		mulu	#NFR,d0
		add.w	d2,d0
		mulu	#24,d0
		lea	Frames,a0
		add.l	d0,a0
		cmp.l	#$80000,16(a0)
		bcs.s	.x
		cmp.l	f_ck(a5),a0
		beq.s	.x
		cmp.l	f_ck+4(a5),a0
		beq.s	.x
		cmp.l	f_ck+8(a5),a0
		beq.s	.x
		bsr.s	.start
		bra.s	.go
.start		moveq	#0,d1			; der Platz, den keine der beiden Listen zeigt
.slot		cmp.w	f_clast(a5),d1
		beq.s	.ns
		cmp.w	f_cprev(a5),d1
		bne.s	.ok
.ns		addq.w	#1,d1
		bra.s	.slot
.ok		move.l	a0,f_pfh(a5)
		clr.w	f_pfpos(a5)
		move.w	d1,f_pfslot(a5)
		lsl.w	#2,d1
		clr.l	f_ck(a5,d1.w)
		rts
.go		move.l	f_pfh(a5),a0
		move.l	16(a0),a1
		move.w	f_pfslot(a5),d1
		lsl.w	#2,d1
		move.l	f_cadr(a5,d1.w),a2
		move.w	22(a0),d0
		lsr.w	#5,d0
		move.w	f_pfpos(a5),d3
		add.w	d4,f_pfpos(a5)
		sub.w	d3,d0			; Rest - 1
		cmp.w	d4,d0
		blt.s	.last
		move.w	d4,d0
		subq.w	#1,d0
		bra	CopyBlocks
.last		clr.l	f_pfh(a5)
		clr.l	f_want(a5)
		move.l	a0,f_ck(a5,d1.w)
		tst.w	d0
		bpl	CopyBlocks
.x		rts

DrawFighter:
		move.l	f_hdr(a5),a4
		move.w	f_x(a5),d0
		sub.w	CamDraw,d0
		add.w	4(a4),d0
		move.w	#FEET+1,d1
		sub.w	6(a4),d1
		sub.w	f_h(a5),d1
		move.w	(a4),d2
		move.w	2(a4),d3
		move.l	f_dat(a5),a0
		move.w	d2,d4
		lsl.w	#4,d4
		add.w	d0,d4			; rechter Rand
		tst.w	d7
		beq.s	.back
		cmp.w	BackL,d4		; vorn: nur bei Ueberlappung ausstanzen
		ble.s	.free
		cmp.w	BackR,d0
		blt	DrawBob
.free		moveq	#0,d7
		bra	DrawBob
.back		move.w	d0,BackL
		move.w	d4,BackR
		bra	DrawBob

; d6 = erster Spritekanal (0 vorn, 4 hinten)
SetSprites:	move.l	f_hdr(a5),a4
		lea	fsptr_offs,a2
		add.w	d6,a2
		add.w	d6,a2
		move.l	CurCop,a3
		move.w	f_x(a5),d0
		sub.w	CamDraw,d0
		add.w	12(a4),d0
		add.w	#144,d0			; Bildkoordinate -> HSTART
		move.w	#FEET+1,d1
		sub.w	14(a4),d1
		sub.w	f_h(a5),d1
		move.w	10(a4),d3
		move.w	d3,d5
		addq.w	#1,d5
		lsl.w	#2,d5			; Bytes je Spalte
		moveq	#0,d2
		move.w	20(a4),d2
		add.l	f_dat(a5),d2
		cmp.w	#FSY,d1
		bge.s	.noclip
		move.w	#FSY,d4			; oberhalb gehoeren die Kanaele Schlitten/HUD
		sub.w	d1,d4
		sub.w	d4,d3
		ble	.none
		lsl.w	#2,d4
		ext.l	d4
		add.l	d4,d2
		move.w	#FSY,d1
.noclip		add.w	#TOP,d1
		add.w	d1,d3			; VSTOP
		lsl.w	#8,d1
		lsl.w	#8,d3
		moveq	#3,d7
		move.w	8(a4),d4
.col		move.w	(a2)+,d6
		lea	0(a3,d6.w),a1
		subq.w	#1,d4
		bmi.s	.null
		cmp.w	#460,d0
		bhi.s	.null
		move.w	d2,4(a1)
		swap	d2
		move.w	d2,(a1)
		swap	d2
		move.w	d0,d6
		lsr.w	#1,d6
		or.w	d1,d6
		move.w	d6,8(a1)
		move.w	d0,d6
		and.w	#1,d6
		or.w	d3,d6
		move.w	d6,12(a1)
		bra.s	.nx
.null		move.w	#NULLSPR>>16,(a1)
		move.w	#NULLSPR&$ffff,4(a1)
		clr.w	8(a1)
		clr.w	12(a1)
.nx		ext.l	d5
		add.l	d5,d2
		add.w	#16,d0
		dbf	d7,.col
.pal		; Farben: vorn COLOR17-23, hinten COLOR25-31
		cmp.l	a5,a5
		lea	CO_FSCOL(a3),a1
		lea	fsptr_offs+8,a0
		cmp.l	a0,a2			; Kanalgruppe 0-3 oder 4-7?
		beq.s	.g0
		lea	24(a1),a1
.g0		lea	SprPal,a0
		move.w	f_char(a5),d0
		lsl.w	#3,d0
		add.w	d0,a0
		tst.w	f_flash(a5)
		beq.s	.nf
		lea	SprPal+16,a0		; Trefferblitz
.nf		moveq	#1,d1
.two		move.w	(a0),(a1)
		move.w	2(a0),4(a1)
		move.w	4(a0),8(a1)
		lea	12(a1),a1
		dbf	d1,.two
		rts
.none		moveq	#0,d4
		moveq	#3,d7
		bra	.col
SprPal:		dc.w	$601,$b11,$f43,0
		dc.w	$324,$536,$869,0
		dc.w	$faa,$fdd,$fff,0

DrawProj:	lea	Proj,a4
		bsr.s	.one
		lea	Proj+p_SIZE,a4
.one		tst.w	p_on(a4)
		beq.s	.x
		move.w	p_kind(a4),d0
		add.w	d0,d0
		tst.l	p_vx(a4)
		bpl.s	.r
		addq.w	#1,d0
.r		add.w	d0,d0
		move.w	p_anim(a4),d1
		lsr.w	#2,d1
		and.w	#1,d1
		add.w	d1,d0
		lsl.w	#2,d0
		lea	BallTab,a0
		move.l	0(a0,d0.w),a0
		move.w	p_x(a4),d0
		sub.w	CamDraw,d0
		sub.w	#16,d0
		move.w	#FEET+1-BALLH-12,d1
		moveq	#2,d2
		moveq	#24,d3
		moveq	#1,d7
		bra	DrawBob
.x		rts
BallTab:	dc.l	BALLA0,BALLA1,BALLAL0,BALLAL1,BALLB0,BALLB1,BALLBL0,BALLBL1

DrawSparks:	lea	Sparks,a4
		bsr.s	.one
		lea	Sparks+8,a4
.one		move.w	(a4),d0
		beq.s	.x
		neg.w	d0
		add.w	#12,d0
		lsr.w	#2,d0
		move.w	2(a4),d1
		beq.s	.k
		addq.w	#3,d0
.k		lsl.w	#2,d0
		lea	SparkTab,a0
		move.l	0(a0,d0.w),a0
		move.w	4(a4),d0
		sub.w	CamDraw,d0
		sub.w	#16,d0
		move.w	#FEET+1-16,d1
		sub.w	6(a4),d1
		moveq	#2,d2
		moveq	#32,d3
		moveq	#1,d7
		bra	DrawBob
.x		rts
SparkTab:	dc.l	SPARK0,SPARK1,SPARK2,BSPARK0,BSPARK1,BSPARK2

; ---------------------------------------------------------------- Einblendungen
TEXTROW		equ	4
DrawText:	lea	TextOn,a4
		move.w	CurBuf,d0
		add.w	d0,d0
		add.w	d0,a4
		move.w	TextHit-TextOn(a4),d2
		clr.w	TextHit-TextOn(a4)
		move.w	TextId,d0
		cmp.w	(a4),d0
		bne.s	.new
		tst.w	d2			; angeloescht: nur neu kopieren
		beq.s	.x
		tst.w	d0
		beq.s	.x
		bra.s	.copy
.new
		move.w	d0,(a4)
		move.w	d0,-(sp)
		moveq	#48+64,d0		; alten Text loeschen
		moveq	#TEXTROW,d1
		moveq	#13,d2
		moveq	#36,d3
		bsr	PicDest
		bsr	BlitSafe
		move.l	#$01000000,$40(a6)
		move.w	#PFW-28,$66(a6)
		move.l	a3,$54(a6)
		move.w	#(108<<6)|14,$58(a6)
		move.w	(sp)+,d0
		beq.s	.x
.copy		subq.w	#1,d0
		lsl.w	#2,d0
		lea	.tab(pc,d0.w),a0
		move.l	(a0),a0
		moveq	#48,d0
		moveq	#TEXTROW,d1
		moveq	#13,d2
		moveq	#36,d3
		bra	CopyPic
.x		rts
.tab		dc.l	T_R1,T_R2,T_R3,T_FIGHT,T_KO,T_TIME,T_KLAUS,T_KRAMP,T_DRAW

DrawTitle:	lea	LOGO,a0
		moveq	#3,d0
		moveq	#2,d1
		moveq	#LOGO_W,d2
		moveq	#LOGO_H,d3
		bra	CopyPic

MENUROW		equ	74
DrawMenu:	lea	MenuTxt,a0
		moveq	#0,d5
.l		move.w	d5,d0
		mulu	#13*PFROW,d0
		add.l	#MENUROW*PFROW+8+10,d0
		move.l	CurPF,a1
		add.l	d0,a1
		cmp.w	Menu,d5
		seq	d6
		bsr	Text8
		addq.w	#1,d5
		cmp.w	#4,d5
		bne.s	.l
		rts

; a0 = Text (0-terminiert), a1 = Ziel (Plane 0, 3 Planes verschachtelt), d6 <> 0: Gold statt Weiss
Text8:		movem.l	d5/d7,-(sp)
.c		moveq	#0,d0
		move.b	(a0)+,d0
		beq.s	.e
		lea	chmap,a2
		move.b	0(a2,d0.w),d0
		mulu	#10,d0
		lea	Font8,a2
		add.w	d0,a2
		move.l	a1,a3
		moveq	#0,d3
		moveq	#9,d7
.r		move.b	(a2)+,d0
		move.b	d0,PFW(a3)
		move.b	d0,PFW*2(a3)
		or.b	d0,d3
		move.b	d3,d1
		lsr.b	#1,d1			; Schatten rechts unten
		or.b	d3,d1
		move.b	d0,d2
		not.b	d2
		and.b	d2,d1
		tst.b	d6
		beq.s	.w
		or.b	d0,d1
.w		move.b	d1,(a3)
		move.b	d0,d3
		lea	PFROW(a3),a3
		dbf	d7,.r
		addq.l	#1,a1
		bra.s	.c
.e		movem.l	(sp)+,d5/d7
		rts

; ---------------------------------------------------------------- Laufschrift (Blitter)
SCRROW		equ	8
SCRDST		equ	HUD+SCRROW*PFROW+PFW+4	; nur Plane 1 -> Farbe 2 mit Copperverlauf
Scroller:	bsr	BlitSafe
		move.l	#$e9f00000,$40(a6)	; um 14 rechts, ein Wort versetzt = 2 links
		move.l	#$ffffffff,$44(a6)
		move.w	#PFROW-50,$64(a6)
		move.w	#PFROW-50,$66(a6)
		move.l	#SCRDST+2,$50(a6)
		move.l	#SCRDST,$54(a6)
		move.w	#(16<<6)|25,$58(a6)
		addq.w	#1,ScrSub
		and.w	#7,ScrSub
		bne.s	.x
		bsr	BlitWait
.again		lea	ScrollTxt,a0
		move.w	ScrPos,d0
		moveq	#0,d1
		move.b	0(a0,d0.w),d1
		bne.s	.ok
		clr.w	ScrPos
		bra.s	.again
.ok		addq.w	#1,ScrPos
		lea	chmap,a0
		move.b	0(a0,d1.w),d1
		lsl.w	#5,d1
		lea	Font16,a0
		add.w	d1,a0
		lea	SCRDST+48,a1
		moveq	#15,d0
.g		move.w	(a0)+,(a1)
		lea	PFROW(a1),a1
		dbf	d0,.g
.x		rts

; ---------------------------------------------------------------- Schnee
SnowMove:	move.w	CamX,d0
		move.w	CamOld,d4
		move.w	d0,CamOld
		sub.w	d0,d4
		lsl.w	#5,d4			; Kamerabewegung mitnehmen
		lea	Flakes,a0
		move.w	#320*32,d5
		move.w	#160*32,d6
		moveq	#NFLAKES-1,d7
.l		movem.w	(a0),d0-d3
		add.w	d4,d2
		add.w	d2,d0
		bpl.s	.a
		add.w	d5,d0
.a		cmp.w	d5,d0
		blt.s	.b
		sub.w	d5,d0
.b		add.w	d3,d1
		cmp.w	d6,d1
		blt.s	.c
		sub.w	d6,d1
.c		move.w	d0,(a0)+
		move.w	d1,(a0)+
		addq.l	#4,a0
		dbf	d7,.l
		rts

SnowOld:	lea	FlakeOld,a0
		tst.w	CurBuf
		beq.s	.x
		lea	NFLAKES*4(a0),a0
.x		rts
EraseSnow:	bsr.s	SnowOld
		move.l	CurPF,a1
		addq.l	#8,a1
		moveq	#PFW,d3
		moveq	#NFLAKES-1,d7
.l		move.w	(a0)+,d0
		move.w	(a0)+,d1
		tst.w	d0
		bmi.s	.n
		lea	0(a1,d0.w),a2
		add.w	d3,a2			; Plane 0 ist unter der Flocke ohnehin leer
		bclr	d1,(a2)
		add.w	d3,a2
		bclr	d1,(a2)
.n
		dbf	d7,.l
		rts

DrawSnow:	bsr	BlitWait
		bsr.s	SnowOld
		move.l	CurPF,a1
		addq.l	#8,a1
		lea	Flakes,a3
		lea	RowTab,a4
		moveq	#NFLAKES-1,d7
		tst.w	Mode
		beq.s	SnowSlow
		tst.w	TextId			; Einblendung nicht anknabbern
		bne.s	SnowSlow
		moveq	#PFW,d3
		move.w	#$1fe,d4
.l		move.w	(a3)+,d0
		move.w	(a3)+,d1
		addq.l	#4,a3
		move.w	d0,d2
		lsr.w	#8,d2			; Byte in der Zeile
		lsr.w	#5,d0
		not.w	d0			; Bitnummer (modulo 8)
		lsr.w	#4,d1
		and.w	d4,d1
		add.w	0(a4,d1.w),d2
		move.w	d2,(a0)+
		move.w	d0,(a0)+
		lea	0(a1,d2.w),a2
		bclr	d0,(a2)
		add.w	d3,a2
		bset	d0,(a2)
		add.w	d3,a2
		bset	d0,(a2)
		dbf	d7,.l
		rts
SnowSlow:
.l		move.w	(a3)+,d0
		move.w	(a3)+,d1
		addq.l	#4,a3
		lsr.w	#5,d0
		lsr.w	#5,d1
		tst.w	Mode
		beq.s	.title
		cmp.w	#TEXTROW+36,d1
		blt.s	.skip
		bra.s	.ok
.title		cmp.w	#62,d1
		blt.s	.skip
		cmp.w	#MENUROW+52,d1
		bgt.s	.ok
		cmp.w	#80,d0
		blt.s	.ok
		cmp.w	#232,d0
		blt.s	.skip
.ok		add.w	d1,d1
		move.w	0(a4,d1.w),d1
		move.w	d0,d2
		lsr.w	#3,d2
		add.w	d2,d1
		not.w	d0
		move.w	d1,(a0)+
		move.w	d0,(a0)+
		lea	0(a1,d1.w),a2
		bclr	d0,(a2)
		bset	d0,PFW(a2)
		bset	d0,PFW*2(a2)
		dbf	d7,.l
		rts
.skip		move.l	#-1,(a0)+
		dbf	d7,.l
		rts

; ===========================================================================
;  Copperliste fortschreiben: Parallaxe, Eis-Zeilenrollen, Aurora, Schlitten
; ===========================================================================
UpdateCopper:	move.l	CurCop,a0
		lea	Con1Tab,a1
		lea	WofTab,a2
		move.w	CamDraw,d6
		lea	CamDone,a3		; Kamera steht? dann nur Wellen und Himmel
		lea	IceRegs,a5
		move.w	CurBuf,d0
		beq.s	.c0
		addq.l	#2,a3
		lea	12(a5),a5
.c0		move.w	d6,d0
		addq.w	#1,d0
		tst.w	Mode
		beq.s	.full
		cmp.w	(a3),d0
		beq	.ice
.full		move.w	d0,(a3)
		move.w	d6,d0			; Himmel 1/8
		lsr.w	#3,d0
		add.w	#40,d0
		add.w	d0,d0
		move.w	0(a2,d0.w),d5		; Wortversatz Himmel
		move.w	0(a1,d0.w),d0
		move.w	d0,TitSky
		bsr	set_sky
		move.l	#BGPIC,d1
		move.w	d5,d2
		ext.l	d2
		add.l	d2,d1
		lea	CO_BGPTR(a0),a3
		moveq	#2,d3
.bp		move.w	d1,4(a3)
		swap	d1
		move.w	d1,(a3)
		swap	d1
		add.l	#BGW,d1
		addq.l	#8,a3
		dbf	d3,.bp
		move.w	d6,d0			; Berge 1/4
		lsr.w	#2,d0
		add.w	d0,d0
		move.w	0(a2,d0.w),d4
		move.w	d4,d3
		sub.w	d5,d3
		add.w	#BGW*3-42,d3
		move.w	d3,MOD_SKYEND(a0)
		move.w	0(a1,d0.w),d0
		move.w	d0,TitMount
		bsr	set_mount
		move.w	d6,d0			; Dorf 1/2
		lsr.w	#1,d0
		add.w	d0,d0
		move.w	0(a2,d0.w),d5
		move.w	d5,d3
		sub.w	d4,d3
		add.w	#BGW*3-42,d3
		move.w	d3,MOD_MOUNTEND(a0)
		move.w	0(a1,d0.w),d0
		bsr	set_town
		move.w	d5,d4			; Eis: jede Zeile eigener Faktor 0.5 .. 1.3
		moveq	#0,d0
		move.w	d6,d0
		swap	d0
		lsr.l	#1,d0
		moveq	#0,d1
		move.w	d6,d1
		mulu	#820,d1
		move.w	#BGW*3-42,d5
		bsr	set_floor
		movem.l	d0/d1/d4,(a5)
.ice		movem.l	(a5),d0/d1/d4
		move.w	#BGW*3-42,d5
		move.w	Frame,d2
		lsr.w	#2,d2
		and.w	#15,d2
		add.w	d2,d2
		lea	Ripple,a3
		add.w	d2,a3
		bsr	set_ice
		; --- Polarlicht: je Bild die halben Zeilen (entfaellt, wenn die Zeit knapp ist)
		bsr	Beam
		cmp.w	#BLTDONE_LINE,d0
		bge.s	.do
		cmp.w	#130,d0
		bgt.s	.a1
.do
		moveq	#0,d0
		move.w	Variant,d0
		lsl.w	#4,d0
		move.w	Frame,d1
		lsr.w	#3,d1
		and.w	#15,d1
		add.w	d1,d0
		mulu	#64*14,d0
		lea	Aurora,a1
		add.l	d0,a1
		btst	#1,Frame+1
		beq.s	.a0
		lea	14(a1),a1
		bsr	aurora1
		bra.s	.a1
.a0		bsr	aurora0
.a1		bsr	SleighCop
		move.w	TitMount,d5		; CON1 Berge
		move.w	TitSky,d4		; CON1 Himmel
		tst.w	Mode
		bne.s	.x
		; --- Titel: Logo schwingt zeilenweise, Eisfarbe laeuft durch
		lea	con1_offs+36*2,a1
		lea	sintab,a2
		move.w	Frame,d0
		add.w	d0,d0
		add.w	d0,d0
		moveq	#57,d7
		moveq	#68-36,d6
.w		and.w	#$1fe,d0
		move.w	0(a2,d0.w),d1
		ext.w	d1
		muls	#7,d1
		asr.w	#7,d1
		addq.w	#8,d1
		tst.w	d6
		bgt.s	.sk
		move.w	d5,d4
.sk		subq.w	#1,d6
		or.w	d4,d1
		move.w	(a1)+,d2
		move.w	d1,0(a0,d2.w)
		add.w	#10,d0
		dbf	d7,.w
		lea	rast_offs,a1
		lea	IceCols,a2
		move.w	Frame,d0
		lsr.w	#1,d0
		moveq	#34,d7
.r		and.w	#15,d0
		move.w	d0,d1
		add.w	d1,d1
		move.w	(a1)+,d2
		move.w	0(a2,d1.w),0(a0,d2.w)
		addq.w	#1,d0
		dbf	d7,.r
.x		rts
IceCols:	dc.w	$24c,$36d,$48e,$5af,$6bf,$8df,$aef,$cff,$fff,$cff,$aef,$8df,$6bf,$5af,$48e,$36d
Ripple:		rept	3
		dc.w	1,1,2,2,2,2,1,1,1,1,0,0,0,0,1,1
		endr

SleighCop:	lea	slptr_offs,a1
		move.l	#SLEIGH0,d1
		move.w	Frame,d0
		and.w	#8,d0
		beq.s	.f
		move.l	#SLEIGH1,d1
.f		move.w	SleighX,d0
		add.w	#144,d0
		moveq	#0,d5
		tst.w	SleighT
		sne	d5
		moveq	#7,d7
.l		move.w	(a1)+,d2
		lea	0(a0,d2.w),a2
		tst.b	d5
		bne.s	.null
		cmp.w	#460,d0
		bhi.s	.null
		move.w	d1,4(a2)
		swap	d1
		move.w	d1,(a2)
		swap	d1
		move.w	d0,d3
		lsr.w	#1,d3
		or.w	#(TOP+SLY)<<8,d3
		move.w	d3,8(a2)
		move.w	d0,d3
		and.w	#1,d3
		or.w	#((TOP+SLY+22)<<8)|$80,d3	; ATTACH: 15 Farben
		move.w	d3,12(a2)
		bra.s	.n
.null		move.w	#NULLSPR>>16,(a2)
		move.w	#NULLSPR&$ffff,4(a2)
		clr.w	8(a2)
		clr.w	12(a2)
.n		add.l	#SLEIGHSZ,d1
		btst	#0,d7
		bne.s	.s
		add.w	#16,d0
.s		dbf	d7,.l
		rts

; ===========================================================================
;  HUD (einfach gepuffert, liegt zwischen den beiden Spielfeldpuffern)
; ===========================================================================
HUDX		equ	HUD+8
DrawHud:	move.w	HudMode,d0
		bne	.built
		lea	HUD,a0
		move.w	#PFROW*32/16-1,d0
.c		clr.l	(a0)+
		clr.l	(a0)+
		clr.l	(a0)+
		clr.l	(a0)+
		dbf	d0,.c
		move.w	#1,HudMode
		tst.w	Mode
		beq	.x
		lea	HUDX+6*PFROW+PFW+5,a0	; Rahmen der Energiebalken
		bsr	.frame
		lea	HUDX+15*PFROW+PFW+5,a0
		bsr	.frame
		lea	HUDX+7*PFROW+PFW+5,a0	; Balkenflaeche: Plane 1 gesetzt
		moveq	#7,d1
.f		moveq	#11,d0
		move.l	a0,a1
.g		st	(a1)
		st	16(a1)
		addq.l	#1,a1
		dbf	d0,.g
		lea	PFROW(a0),a0
		dbf	d1,.f
		moveq	#0,d6
		lea	NameKlaus,a0
		lea	HUDX+18*PFROW+5,a1
		bsr	Text8
		lea	NameKrampus,a0
		lea	HUDX+18*PFROW+26,a1
		bsr	Text8
		moveq	#1,d6			; Rundensiege als Sterne
		lea	Stars,a0
		move.w	Fighter1+f_wins,d0
		bsr.s	.stars
		lea	HUDX+18*PFROW+14,a1
		bsr	Text8
		lea	Stars,a0
		move.w	Fighter2+f_wins,d0
		bsr.s	.stars
		lea	HUDX+18*PFROW+21,a1
		bsr	Text8
		move.l	#-1,HudShown
		move.l	#-1,HudShown+4
		move.w	#-1,TimeShown
		bra.s	.built
.stars		and.w	#3,d0
		lsl.w	#2,d0
		add.w	d0,a0
		rts
.frame		moveq	#11,d0
.fr		st	(a0)
		st	PFW(a0)
		st	16(a0)
		st	PFW+16(a0)
		addq.l	#1,a0
		dbf	d0,.fr
.x		rts
.built		tst.w	Mode
		beq.s	.x
		btst	#0,Frame+1		; je Bild nur ein Balken
		beq.s	.p2
		move.l	Fighter1+f_hp,d0
		cmp.l	HudShown,d0
		beq.s	.p2
		move.l	d0,HudShown
		lea	HUDX+7*PFROW+5,a1
		moveq	#0,d5
		bsr.s	DrawBar
.p2		btst	#0,Frame+1
		bne.s	.tm
		move.l	Fighter2+f_hp,d0
		cmp.l	HudShown+4,d0
		beq.s	.tm
		move.l	d0,HudShown+4
		lea	HUDX+7*PFROW+21,a1
		moveq	#1,d5
		bsr.s	DrawBar
.tm		move.w	TimeSec,d0
		cmp.w	TimeShown,d0
		beq.s	.x
		move.w	d0,TimeShown
		ext.l	d0
		divu	#10,d0
		lea	HUDX+6*PFROW+17,a1
		bsr.s	.dig
		swap	d0
		lea	HUDX+6*PFROW+19,a1
.dig		move.w	d0,d1
		mulu	#108,d1
		lea	Digits,a0
		add.w	d1,a0
		moveq	#2,d2
.pl		move.l	a1,a2
		moveq	#17,d1
.rw		move.b	(a0)+,(a2)		; ungerade Adresse
		move.b	(a0)+,1(a2)
		lea	PFROW(a2),a2
		dbf	d1,.rw
		lea	PFW(a1),a1
		dbf	d2,.pl
		rts

; d0 = hp.w:hpshow.w, a1 = Ziel Plane 0, d5 = 0 Verlust links, 1 rechts
DrawBar:	move.w	#HPMAX,d1
		sub.w	d0,d1			; fehlend (dunkelrot)
		swap	d0
		move.w	#HPMAX,d2
		sub.w	d0,d2			; fehlend inkl. frischem Schaden (weiss)
		lea	LineBuf,a0
		moveq	#11,d7
.b		move.w	d1,d0
		bsr.s	.mask
		move.b	d0,d3
		move.w	d2,d0
		bsr.s	.mask
		eor.b	d3,d0
		tst.w	d5
		beq.s	.l
		lea	RevTab,a2		; rechts: gespiegelt, Bytes von hinten
		and.w	#$ff,d3
		move.b	0(a2,d3.w),d3
		and.w	#$ff,d0
		move.b	0(a2,d0.w),d0
		move.b	d3,0(a0,d7.w)
		move.b	d0,20(a0,d7.w)
		bra.s	.n
.l		moveq	#11,d4
		sub.w	d7,d4
		move.b	d3,0(a0,d4.w)
		move.b	d0,20(a0,d4.w)
.n		subq.w	#8,d1
		subq.w	#8,d2
		dbf	d7,.b
		moveq	#7,d7
.r		move.l	a0,a2
		move.l	a1,a3
		moveq	#11,d0
.c		move.b	20(a2),PFW*2(a3)
		move.b	(a2)+,(a3)+
		dbf	d0,.c
		lea	PFROW(a1),a1
		dbf	d7,.r
		rts
.mask		ble.s	.m0			; Flags aus move.w dx,d0
		cmp.w	#8,d0
		bge.s	.mf
		moveq	#-1,d4
		lsr.b	d0,d4
		not.b	d4
		move.b	d4,d0
		rts
.m0		moveq	#0,d0
		rts
.mf		moveq	#-1,d0
		rts

		include	"build/texts.i"
