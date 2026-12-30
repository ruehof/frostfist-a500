; ===========================================================================
;  Laden, Spiegelbilder, Tabellen, Copperlisten
; ===========================================================================
LSCR		equ	PFB			; Ladeschirm: 40 Bytes breit
LCOP		equ	PFB+4096
LoadScreen:	lea	LSCR,a0
		move.w	#1023,d0
.c		clr.l	(a0)+
		dbf	d0,.c
		lea	LoadTxt,a0
		lea	LSCR,a1
		move.w	#959/4,d0
.t		move.l	(a0)+,(a1)+
		dbf	d0,.t
		lea	LCOP,a0
		lea	.head(pc),a1
.h		move.l	(a1)+,d0
		beq.s	.g
		move.l	d0,(a0)+
		bra.s	.h
.g		move.w	#$3007,d0		; Farbverlauf ueber den ganzen Schirm
		moveq	#0,d1
.l		move.w	d0,(a0)+
		move.w	#$fffe,(a0)+
		move.w	#$180,(a0)+
		move.w	d1,d2
		lsr.w	#4,d2
		cmp.w	#15,d2
		ble.s	.m
		moveq	#15,d2
.m		move.w	d2,d3
		lsr.w	#1,d3
		lsl.w	#4,d3
		or.w	d3,d2
		move.w	d2,(a0)+
		move.w	#$182,(a0)+		; Schrift rot-weiss gestreift
		move.w	#$fff,d3
		btst	#2,d1
		beq.s	.s
		move.w	#$f33,d3
.s		move.w	d3,(a0)+
		addq.w	#1,d1
		add.w	#$100,d0
		cmp.w	#$f807,d0
		bne.s	.l
		move.l	#$fffffffe,(a0)
		move.l	#LCOP,$80(a6)
		move.w	d0,$88(a6)
		move.w	#$8390,$96(a6)
		rts
.head		dc.l	$008e7081,$0090a0c1,$00920038,$009400d0,$01001200,$01020000,$01040000
		dc.l	$01080000,$00e00000+(LSCR>>16),$00e20000+(LSCR&$ffff),0

LoadProgress:	movem.l	d0-d3/a0-a1,-(sp)		; Balken waechst mit jeder Spur
		addq.w	#1,PTime
		move.w	PTime,d0
		mulu	#288,d0
		divu	#CHIPTRACKS+FASTTRACKS,d0
		lea	LSCR+30*40+2,a0
		moveq	#0,d1
.x		cmp.w	d0,d1
		bge.s	.e
		move.w	d1,d2
		lsr.w	#3,d2
		moveq	#6,d3
		lea	0(a0,d2.w),a1
.y		move.b	#$ff,(a1)
		lea	40(a1),a1
		dbf	d3,.y
		addq.w	#8,d1
		bra.s	.x
.e		movem.l	(sp)+,d0-d3/a0-a1
		rts

; Spiegelbilder aller Kaempferbilder ins Fast-RAM rechnen
MakeMirror:	lea	RevTab,a0
		moveq	#0,d0
.rt		move.w	d0,d1
		moveq	#7,d2
.rb		lsr.b	#1,d1
		addx.b	d3,d3
		dbf	d2,.rb
		move.b	d3,(a0)+
		addq.w	#1,d0
		cmp.w	#256,d0
		bne.s	.rt
		lea	Frames,a0		; Adressen mit Bit 31 = relativ zum Fast-RAM
		move.w	#NFR*4-1,d0
.fx		move.l	16(a0),d1
		bpl.s	.fn
		bclr	#31,d1
		add.l	FastData,d1
		move.l	d1,16(a0)
.fn		lea	24(a0),a0
		dbf	d0,.fx
		lea	Frames,a4		; Klaus: Original rechts(0), Spiegel links(1)
		lea	Frames+NFR*24,a5
		bsr.s	.set
		lea	Frames+NFR*24*3,a4	; Krampus: Original links(3), Spiegel rechts(2)
		lea	Frames+NFR*24*2,a5
.set		moveq	#NFR-1,d7
.one		move.l	16(a4),a0
		move.l	16(a5),a1
		lea	RevTab,a2
		moveq	#0,d0
		move.w	(a4),d0
		add.w	d0,d0			; Bytes je Zeile
		move.w	2(a4),d1
		lsl.w	#2,d1
		subq.w	#1,d1
		moveq	#0,d2
.row		lea	0(a1,d0.w),a3
		move.w	d0,d3
		subq.w	#1,d3
.by		move.b	(a0)+,d2
		move.b	0(a2,d2.w),-(a3)
		dbf	d3,.by
		add.w	d0,a1
		dbf	d1,.row
		move.w	8(a4),d4		; Sprite-Spalten in umgekehrter Folge
		move.w	10(a4),d5
		addq.w	#1,d5
		move.w	d5,d6
		lsl.w	#2,d6			; Bytes je Spalte
		move.w	d4,d3
		subq.w	#1,d3
		mulu	d6,d3
		add.l	d3,a1
		subq.w	#1,d4
.col		move.w	d5,d1
		add.w	d1,d1
		subq.w	#1,d1
		move.l	a1,a3
.sw		move.b	(a0)+,d2
		move.b	0(a2,d2.w),1(a3)
		move.b	(a0)+,d2
		move.b	0(a2,d2.w),(a3)
		addq.l	#2,a3
		dbf	d1,.sw
		sub.w	d6,a1
		dbf	d4,.col
		lea	24(a4),a4
		lea	24(a5),a5
		dbf	d7,.one
		rts

InitTables:	lea	RowTab,a0
		moveq	#0,d0
		move.w	#159,d1
.r		move.w	d0,(a0)+
		add.w	#PFROW,d0
		dbf	d1,.r
		lea	Con1Tab,a0
		lea	WofTab,a1
		moveq	#0,d0
.s		move.w	d0,d1
		neg.w	d1
		and.w	#15,d1
		lsl.w	#4,d1
		move.w	d1,(a0)+
		move.w	d0,d1
		add.w	#15,d1
		lsr.w	#4,d1
		subq.w	#1,d1
		add.w	d1,d1
		move.w	d1,(a1)+
		addq.w	#1,d0
		cmp.w	#288,d0
		bne.s	.s
		rts

InitCopper:	lea	CopTempl,a0
		lea	COP1,a1
		lea	COP2,a2
		move.w	#COPLEN/4-1,d0
.c		move.l	(a0)+,d1
		move.l	d1,(a1)+
		move.l	d1,(a2)+
		dbf	d0,.c
		move.w	#PFA-HUD-31*PFROW-42,COP1+CO_PF1JMP	; Sprung per Modulo: HUD -> Spielfeld
		move.w	#PFB-HUD-31*PFROW-42,COP2+CO_PF1JMP
		rts

; d0 = Variante (0 Nacht, 1 Abendrot, 2 Morgen): Zeilenpaletten in beide Listen
SetPalette:	move.w	d0,Variant
		mulu	#LINES*14,d0
		lea	Pals,a0
		add.l	d0,a0
		lea	pal_offs,a1
		lea	COP1,a2
		lea	COP2,a3
		move.w	#LINES*7-1,d1
.p		move.w	(a1)+,d2
		move.w	(a0)+,d3
		move.w	d3,0(a2,d2.w)
		move.w	d3,0(a3,d2.w)
		dbf	d1,.p
		rts

InitSnow:	lea	Flakes,a2
		moveq	#NFLAKES-1,d7
.f		bsr	Rnd
		move.w	d0,d2
		mulu	#320,d2
		swap	d2
		lsl.w	#5,d2
		move.w	d2,(a2)+		; x (11.5)
		bsr	Rnd
		mulu	#159,d0
		swap	d0
		lsl.w	#5,d0
		move.w	d0,(a2)+		; y (11.5)
		bsr	Rnd
		and.w	#31,d0
		sub.w	#24,d0
		move.w	d0,(a2)+		; vx
		bsr	Rnd
		and.w	#31,d0
		add.w	#18,d0
		move.w	d0,(a2)+		; vy
		dbf	d7,.f
		rts

InitFighters:	lea	Fighter1,a5
		move.w	#0,f_char(a5)
		move.l	#CACHE,d0
		bsr.s	.sl
		lea	Fighter2,a5
		move.w	#1,f_char(a5)
.sl		lea	f_cadr(a5),a0
		moveq	#2,d1
.s		move.l	d0,(a0)+
		add.l	#CSLOT,d0
		dbf	d1,.s
		rts
