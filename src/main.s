; ===========================================================================
;  F R O S T F A U S T   -   Klaus gegen Krampus
;  Amiga 500 (OCS, 68000, 512 KB Chip + 512 KB Fast/Slow), PAL, 50 Bilder/s
;  Hauptprogramm.  a6 zeigt ueberall auf $dff000.
; ===========================================================================
		include	"build/equ.i"
		ifnd	ORGADR
ORGADR		equ	$c10000
		endif
		org	ORGADR

PP		macro
		ifd	PROF
		moveq	#\1,d1
		bsr	ProfPt
		endc
		endm
BLTDONE_LINE	equ	TOP+LINES		; ab hier loescht der Copper
CAMMAX		equ	176
HPMAX		equ	96
VISW		equ	310			; sichtbare Breite ($91-$1c7)
NFLAKES		equ	28

; --- Eingabebits
B_UP		equ	0
B_DOWN		equ	1
B_LEFT		equ	2
B_RIGHT		equ	3
B_A		equ	4
B_B		equ	5
; --- Zustaende
S_IDLE		equ	0
S_WALK		equ	1
S_CROUCH	equ	2
S_JUMP		equ	3
S_ATK		equ	4
S_AIRATK	equ	5
S_HIT		equ	6
S_BLOCK		equ	7
S_SPIN		equ	8
S_KNOCK		equ	9			; ab hier unverwundbar
S_LIE		equ	10
S_GETUP		equ	11
S_WIN		equ	12
S_DEAD		equ	13
; --- Kaempfer-Struktur
		rsreset
f_x		rs.l	1			; 16.16 Weltkoordinate
f_h		rs.l	1			; 16.16 Hoehe ueber dem Eis
f_vx		rs.l	1
f_vy		rs.l	1
f_anim		rs.l	1
f_atime		rs.w	1
f_frame		rs.w	1
f_state		rs.w	1
f_face		rs.w	1			; 0 rechts, 1 links
f_hp		rs.w	1
f_hpshow	rs.w	1
f_in		rs.w	1
f_old		rs.w	1
f_cmd		rs.w	1
f_hit		rs.w	1
f_stun		rs.w	1
f_qcf		rs.w	1			; Restzeit "gerade unten gewesen"
f_qcb		rs.w	1
f_flash		rs.w	1
f_wins		rs.w	1
f_ctl		rs.w	1			; 0 Joystick 2/WASD, 1 Joystick 1/Cursor, 2 Computer
f_char		rs.w	1			; 0 Klaus, 1 Krampus
f_aitime	rs.w	1
f_aiin		rs.w	1
f_push		rs.l	1			; Rueckstoss, klingt ab
f_ck		rs.l	3			; Header der gecachten Bilder
f_clast		rs.w	1
f_cprev		rs.w	1
f_cadr		rs.l	3			; Cache-Puffer im Chip-RAM
f_want		rs.l	1			; dringend benoetigtes Bild
f_pfh		rs.l	1			; laufender Vorabruf: Header,
f_pfpos		rs.w	1			;   schon kopierte 32er-Bloecke,
f_pfslot	rs.w	1			;   Zielplatz
f_hdr		rs.l	1			; aktueller Bildheader
f_dat		rs.l	1			; Bilddaten im Chip-RAM
f_combo		rs.w	1
f_astart	rs.l	1
f_SIZE		rs.b	0

Start:		bra.w	Entry
CodeSize:	dc.l	0			; vom Build eingetragen (Lage der Relokation)

; ---------------------------------------------------------------------------
Entry:		lea	Start(pc),a0		; selbst relozieren
		move.l	a0,d1
		sub.l	#Start,d1
		move.l	CodeSize(pc),d0
		lea	0(a0,d0.l),a1
.rel		moveq	#0,d0
		move.w	(a1)+,d0
		beq.s	.reldone
		cmp.w	#$ffff,d0
		bne.s	.r1
		add.l	#$fffe,a0
		bra.s	.rel
.r1		add.l	d0,a0
		add.l	d1,(a0)
		bra.s	.rel
.reldone	lea	$dff000,a6
		move.l	#BssEnd+15,d0
		and.b	#$f0,d0
		lea	Bss,a0
		move.w	#(BssEnd-Bss)/2-1,d1
.bss		clr.w	(a0)+
		dbf	d1,.bss
		move.l	d0,FastData
		bsr	SetupVectors
		bsr	LoadScreen
		move.l	#CODETRACKS+1,d2	; Chip-Image
		lea	CHIPIMG,a0
		move.l	#CHIPLEN,d3
		bsr	LoadTracks
		move.l	#CODETRACKS+1+CHIPTRACKS,d2
		move.l	FastData,a0
		move.l	#FASTFILE,d3
		beq.s	.nofast
		bsr	LoadTracks
.nofast		bsr	MakeMirror
		bsr	InitTables
		move.w	#$7fff,$96(a6)
		lea	PFA,a0			; Bildpuffer + HUD loeschen
		move.w	#(COP1-PFA)/4-1,d0
.clr		clr.l	(a0)+
		dbf	d0,.clr
		bsr	InitCopper
		bsr	InitSnow
		bsr	InitFighters
		bsr	GoTitle
		move.l	#COP1,$80(a6)
		move.w	d0,$88(a6)
		move.w	#$7fff,$9c(a6)
		move.w	#$c020,$9a(a6)		; VBI an
.vb		tst.w	VbiCnt
		beq.s	.vb
		move.w	#$83e0,$96(a6)		; BPL, COP, BLT, SPR
		move.w	#$ff00,$34(a6)
		move.w	#1,MusicOn
		bra	MainLoop

FastData:	dc.l	0

SetupVectors:	lea	$8.w,a0
		moveq	#61,d0
.v		move.l	#Dummy,(a0)+
		dbf	d0,.v
		move.l	#Vbi,$6c.w
		move.w	#$2000,sr
		rts
Dummy:		move.w	#$7fff,$dff09c
		rte

; ===========================================================================
;  Hauptschleife: Start immer an der letzten sichtbaren Zeile.
;  Copper loescht den eben gezeigten Puffer, waehrenddessen laeuft die Logik,
;  danach zeichnen die Blits im Vertical Blank.
; ===========================================================================
MainLoop:	bsr	Beam			; zu spaet dran? dann erst naechstes Bild abwarten
		cmp.w	#BLTDONE_LINE-2,d0
		bge.s	MainLoop
		move.w	#2,$2e(a6)		; CDANG: jetzt darf der Copper loeschen
.wait		bsr	Beam
		cmp.w	#BLTDONE_LINE,d0
		blt.s	.wait
		move.w	VbiCnt,d0
		move.w	d0,LoopVbi
		sub.w	LastVbi,d0		; ausgelassene Bilder zaehlen
		subq.w	#1,d0
		ble.s	.nodrop
		add.w	d0,PerfDrops
.nodrop		move.w	VbiCnt,LastVbi
		; fertige Liste anzeigen, andere bearbeiten
		move.l	CurCop,$80(a6)
		eor.w	#1,CurBuf
		bne.s	.b1
		move.l	#COP1,CurCop
		move.l	#PFA,CurPF
		bra.s	.b2
.b1		move.l	#COP2,CurCop
		move.l	#PFB,CurPF
.b2		addq.w	#1,Frame
		bsr	ReadInput
		bsr	GameLogic
		PP	0
		lea	Fighter1,a5		; Bilddaten holen, waehrend der Copper loescht
		bsr	FetchFrame
		lea	Fighter2,a5
		bsr	FetchFrame
		PP	1
		bsr	WaitClear		; Copper-Blits abwarten
		PP	2
		bsr	DrawAll
		PP	3
		bsr	UpdateCopper
		bsr	DrawSnow
		PP	4
		bsr	DrawHud
		lea	Fighter1,a5
		bsr	Prefetch
		lea	Fighter2,a5
		bsr	Prefetch
		; --- Messung: wie viele Rasterzeilen hat das Bild gebraucht?
		bsr	Beam
		move.w	VbiCnt,d1
		sub.w	LoopVbi,d1
		mulu	#312,d1
		add.w	d1,d0
		sub.w	#BLTDONE_LINE,d0
		move.w	d0,PerfLast
		cmp.w	PerfMax,d0
		ble.s	.nm
		move.w	d0,PerfMax
.nm		ext.l	d0
		add.l	d0,PerfSum
		addq.l	#1,PerfCnt
		tst.w	PerfMode		; Taste R: Restzeit als roter Rahmen
		beq	MainLoop
		move.w	#$800,$180(a6)
		bra	MainLoop

		ifd	PROF
; Messpunkt d1 = Nummer: Summe und Maximum der Zeilen seit Bildbeginn
ProfPt:		movem.l	d0-d2/a0,-(sp)
		bsr.s	Beam
		move.w	VbiCnt,d2
		sub.w	LoopVbi,d2
		mulu	#312,d2
		add.w	d2,d0
		sub.w	#BLTDONE_LINE,d0
		lea	ProfTab,a0
		lsl.w	#3,d1
		add.w	d1,a0
		ext.l	d0
		add.l	d0,(a0)+
		cmp.l	(a0),d0
		ble.s	.x
		move.l	d0,(a0)
.x		movem.l	(sp)+,d0-d2/a0
		rts
		endc
Beam:		move.l	$4(a6),d0		; -> d0.w Rasterzeile
		lsr.l	#8,d0
		and.w	#$1ff,d0
		rts

WaitClear:	btst	#4,$1f(a6)		; Copper meldet "fertig geloescht"
		bne.s	.ok
		move.w	VbiCnt,d0
		cmp.w	LoopVbi,d0
		beq.s	WaitClear
.ok		rts

; Blitter frei? (und nicht dem Copper in die Quere kommen)
BlitWait:	btst	#6,$2(a6)
.w		btst	#6,$2(a6)
		bne.s	.w
		rts
BlitSafe:	bsr.s	BlitWait
		bsr.s	Beam
		cmp.w	#BLTDONE_LINE-7,d0
		blt.s	.ok
		btst	#4,$1f(a6)
		beq.s	BlitSafe
.ok		rts

; ===========================================================================
;  Vertical-Blank-Interrupt: Musik, Effekte, Tastatur, Zaehler
; ===========================================================================
Vbi:		movem.l	d0-d7/a0-a6,-(sp)
		lea	$dff000,a6
		btst	#5,$1f(a6)
		beq.s	.end
		move.w	#$0030,$9c(a6)		; VBI quittieren, Copper-Merker zuruecksetzen
		move.w	#$0030,$9c(a6)
		move.w	#0,$2e(a6)		; Copper-Blits sperren, bis das naechste Bild fertig ist
		addq.w	#1,VbiCnt
		bsr	Keyboard
		tst.w	MusicOn
		beq.s	.end
		bsr	Music
.end		movem.l	(sp)+,d0-d7/a0-a6
		rte

Keyboard:	tst.b	KeyAck
		beq.s	.n
		clr.b	KeyAck
		and.b	#$bf,$bfee01		; Handshake beenden
.n		btst	#3,$bfed01
		beq.s	.no
		moveq	#0,d0
		move.b	$bfec01,d0
		or.b	#$40,$bfee01
		move.b	#1,KeyAck
		not.b	d0
		ror.b	#1,d0
		lea	Keys,a0
		moveq	#0,d1
		move.b	d0,d1
		and.w	#$7f,d1
		tst.b	d0
		smi	d2			; losgelassen?
		not.b	d2
		move.b	d2,0(a0,d1.w)
		beq.s	.no
		move.b	d1,LastKey
		cmp.b	#$13,d1
		bne.s	.no
		eor.w	#1,PerfMode
.no		rts

; ---------------------------------------------------------------------------
;  Musik + Effekte.  Kanal 0 Schlagzeug, 1 Bass, 2 Glocken, 3 Streicher/Effekt
;  Ablauf ohne Warteschleifen: Tick n-1 DMA aus, Tick 0 neue Werte, Tick 1 Loop
; ---------------------------------------------------------------------------
MUSSPEED	equ	4
Music:		lea	Chans,a4
		move.w	MusTick,d0
		addq.w	#1,d0
		cmp.w	#MUSSPEED,d0
		blt.s	.t
		moveq	#0,d0
.t		move.w	d0,MusTick
		cmp.w	#MUSSPEED-1,d0
		beq	.pre
		tst.w	d0
		beq.s	.row
		cmp.w	#1,d0
		beq	.loops
		bra	.sfx
.row		move.l	MusPos,a0		; vorbereitete Zeile starten
		lea	$a0(a6),a1
		moveq	#0,d5
		moveq	#3,d7
.ch		move.b	(a0),d0
		beq.s	.next
		cmp.w	#0,d7
		bne.s	.free
		tst.w	SfxTime			; Kanal 3 gerade vom Effekt belegt
		bne.s	.next
.free		cmp.b	#255,d0
		bne.s	.play
		move.w	#0,8(a1)
		bra.s	.next
.play		and.w	#$ff,d0
		subq.w	#1,d0
		lsl.w	#3,d0
		lea	smp_tab,a2
		add.w	d0,a2
		move.l	(a2)+,d1
		move.l	d1,(a1)
		move.w	(a2)+,4(a1)
		moveq	#0,d2
		move.b	1(a0),d2
		move.w	d2,8(a1)
		move.w	2(a0),6(a1)
		move.w	(a2),d3
		bne.s	.lp
		move.l	#NULLSMP,d1
		moveq	#1,d3
.lp		move.l	d1,(a4)
		move.w	d3,4(a4)
		moveq	#3,d4
		sub.w	d7,d4
		bset	d4,d5
.next		addq.l	#4,a0
		lea	16(a1),a1
		addq.l	#6,a4
		dbf	d7,.ch
		cmp.l	#Song+SONGLEN,a0
		blt.s	.pos
		lea	Song+SONGLOOP,a0
.pos		move.l	a0,MusPos
		move.w	d5,MusTrig
		or.w	#$8000,d5
		move.w	d5,$96(a6)
		bra.s	.sfx
.loops		move.w	MusTrig,d5
		lea	$a0(a6),a1
		moveq	#0,d4
.l1		btst	d4,d5
		beq.s	.l2
		move.l	(a4),(a1)
		move.w	4(a4),4(a1)
.l2		addq.l	#6,a4
		lea	16(a1),a1
		addq.w	#1,d4
		cmp.w	#4,d4
		blt.s	.l1
		bra.s	.sfx
.pre		move.l	MusPos,a0		; DMA der gleich neu angeschlagenen Kanaele aus
		moveq	#0,d5
		moveq	#0,d4
.p1		move.b	(a0),d0
		beq.s	.p2
		cmp.b	#255,d0
		beq.s	.p2
		cmp.w	#3,d4
		bne.s	.p3
		tst.w	SfxTime
		bne.s	.p2
.p3		bset	d4,d5
.p2		addq.l	#4,a0
		addq.w	#1,d4
		cmp.w	#4,d4
		blt.s	.p1
		move.w	d5,$96(a6)
.sfx		; --- Effektkanal
		tst.w	SfxTime
		beq.s	.idle
		subq.w	#1,SfxTime
.idle		move.w	SfxPhase,d0
		beq.s	.new
		subq.w	#1,d0
		bne.s	.ph2
		move.l	SfxPtr,a0		; Phase 1: starten
		move.l	(a0)+,$d0(a6)
		move.w	(a0),$d4(a6)
		move.w	SfxPer,$d6(a6)
		move.w	SfxVol,$d8(a6)
		move.w	#$8008,$96(a6)
		move.w	#2,SfxPhase
		rts
.ph2		move.l	#NULLSMP,$d0(a6)	; Phase 2: Schleife stumm
		move.w	#1,$d4(a6)
		clr.w	SfxPhase
		rts
.new		move.w	SfxReq,d0
		beq.s	.none
		clr.w	SfxReq
		clr.w	SfxPrioN
		subq.w	#1,d0
		lsl.w	#4,d0
		lea	SfxTab,a0
		add.w	d0,a0
		move.w	(a0)+,d1		; Sample
		move.w	(a0)+,SfxPer
		move.w	(a0)+,SfxVol
		move.w	(a0)+,SfxTime
		subq.w	#1,d1
		lsl.w	#3,d1
		lea	smp_tab,a0
		add.w	d1,a0
		move.l	a0,SfxPtr
		move.w	#8,$96(a6)
		move.w	#1,SfxPhase
.none		rts

; d0 = Effektnummer (hoehere Nummer = hoehere Prioritaet)
Sfx:		cmp.w	SfxPrioN,d0
		blt.s	.no
		move.w	d0,SfxPrioN
		move.w	d0,SfxReq
.no		rts
SX_SWISH	equ	1
SX_JUMP		equ	2
SX_BLOCK	equ	3
SX_PUNCH	equ	4
SX_BALL		equ	5
SX_FIRE		equ	6
SX_HEAVY	equ	7
SX_HURT		equ	8
SX_GONG		equ	9
SX_HOHO		equ	10
SX_KRLA		equ	11
SfxTab:		dc.w	SM_SWISH,200,40,8,0,0,0,0
		dc.w	SM_SWISH,320,34,12,0,0,0,0
		dc.w	SM_BLOCK,212,52,8,0,0,0,0
		dc.w	SM_PUNCH,212,64,10,0,0,0,0
		dc.w	SM_BALL,212,56,16,0,0,0,0
		dc.w	SM_BALL,330,60,24,0,0,0,0
		dc.w	SM_HEAVY,230,64,15,0,0,0,0
		dc.w	SM_HURT,424,64,16,0,0,0,0
		dc.w	SM_GONG,212,64,27,0,0,0,0
		dc.w	SM_HOHO,424,64,54,0,0,0,0
		dc.w	SM_KRLA,424,64,62,0,0,0,0

; ===========================================================================
;  Eingabe
; ===========================================================================
ReadInput:	move.w	$c(a6),d0		; Joystick Port 2
		bsr	JoyDir
		btst	#7,$bfe001
		bne.s	.nf
		bset	#B_A,d1
.nf		move.w	$16(a6),d2
		btst	#14,d2
		bne.s	.nb
		bset	#B_B,d1
.nb		lea	Keys,a0
		lea	KeyMap0,a1
		bsr	KeyBits
		move.w	d1,JoyA
		moveq	#0,d1
		cmp.w	#1,Ctl1Used		; Port 1 nur im Zweispielermodus (sonst Maus!)
		bne.s	.nop1
		move.w	$a(a6),d0
		bsr	JoyDir
		btst	#6,$bfe001
		bne.s	.nf2
		bset	#B_A,d1
.nf2		btst	#10,d2
		bne.s	.nop1
		bset	#B_B,d1
.nop1		lea	KeyMap1,a1
		bsr	KeyBits
		move.w	d1,JoyB
		move.w	#$ff00,$34(a6)
		rts
JoyDir:		moveq	#0,d1
		btst	#1,d0
		beq.s	.nr
		bset	#B_RIGHT,d1
.nr		btst	#9,d0
		beq.s	.nl
		bset	#B_LEFT,d1
.nl		move.w	d0,d3
		add.w	d3,d3
		eor.w	d0,d3
		btst	#1,d3
		beq.s	.nd
		bset	#B_DOWN,d1
.nd		btst	#9,d3
		beq.s	.nu
		bset	#B_UP,d1
.nu		rts
KeyBits:	moveq	#0,d3
.k		moveq	#0,d0
		move.b	(a1)+,d0
		bmi.s	.e
		tst.b	0(a0,d0.w)
		beq.s	.n
		bset	d3,d1
.n		addq.w	#1,d3
		bra.s	.k
.e		rts
KeyMap0:	dc.b	$11,$21,$20,$22,$23,$24,-1	; W S A D  F G
KeyMap1:	dc.b	$4c,$4d,$4f,$4e,$27,$28,-1	; Cursor   K L
		even

Rnd:		move.l	Seed,d0			; -> d0.w Zufall
		move.l	d0,d1
		lsl.l	#5,d0
		eor.l	d0,d1
		move.l	d1,d0
		swap	d0
		lsr.w	#1,d0
		eor.w	d0,d1
		move.l	d1,d0
		lsl.l	#7,d0
		add.l	#$3c6ef35f,d0
		eor.l	d1,d0
		move.l	d0,Seed
		swap	d0
		rts

		include	"src/game.i"
		include	"src/draw.i"
PROGRESS	macro
		bsr	LoadProgress
		endm
		include	"src/loader.i"
		include	"src/init.i"

; ===========================================================================
		include	"build/tables.i"
		even
Song:		incbin	"build/song.bin"
Pals:		incbin	"build/pals.bin"
Aurora:		incbin	"build/aurora.bin"
Frames:		incbin	"build/frames.bin"
CopTempl:	incbin	"build/cop.bin"
Digits:		incbin	"build/digits.bin"
Font8:		incbin	"build/font8.bin"
Font16:		incbin	"build/font16.bin"
LoadTxt:	incbin	"build/loadtxt.bin"
		even
Seed:		dc.l	$12345679
CurCop:		dc.l	COP1
CurPF:		dc.l	PFA
MusPos:		dc.l	Song
Perf:		dc.b	'PERF'			; fuer den Test ueber den Emulator auffindbar
PerfLast:	dc.w	0
PerfMax:	dc.w	0
PerfDrops:	dc.w	0
PerfSum:	dc.l	0
PerfCnt:	dc.l	0
PerfMode:	dc.w	0
		cnop	0,4
Bss:
ProfTab:	ds.l	16
VbiCnt:		ds.w	1
LoopVbi:	ds.w	1
LastVbi:	ds.w	1
Frame:		ds.w	1
CurBuf:		ds.w	1
MusicOn:	ds.w	1
MusTick:	ds.w	1
MusTrig:	ds.w	1
Chans:		ds.b	24
SfxReq:		ds.w	1
SfxPrioN:	ds.w	1
SfxPhase:	ds.w	1
SfxTime:	ds.w	1
SfxPer:		ds.w	1
SfxVol:		ds.w	1
SfxPtr:		ds.l	1
JoyA:		ds.w	1
JoyB:		ds.w	1
JoyOld:		ds.w	1
Ctl1Used:	ds.w	1
Keys:		ds.b	128
KeyAck:		ds.b	1
LastKey:	ds.b	1
Mode:		ds.w	1
Phase:		ds.w	1
PTime:		ds.w	1
Menu:		ds.w	1
MenuDirty:	ds.w	1
IdleT:		ds.w	1
Attract:	ds.w	1
Round:		ds.w	1
TimeSec:	ds.w	1
TimeSub:	ds.w	1
TimeShown:	ds.w	1
HitStop:	ds.w	1
Shake:		ds.w	1
Slow:		ds.w	1
CamX:		ds.w	1
CamDraw:	ds.w	1
CamOld:		ds.w	1
Front:		ds.w	1
Variant:	ds.w	1
Winner:		ds.w	1
TextId:		ds.w	1
TextOn:		ds.w	2
TextHit:	ds.w	2			; Loesch-Blit hat die Einblendung beruehrt
TitSky:		ds.w	1
TitMount:	ds.w	1
BackL:		ds.w	1
BackR:		ds.w	1
CamDone:	ds.w	2
IceRegs:	ds.l	6
BufMode:	ds.w	2
ClrIdx:		ds.w	1
SleighX:	ds.w	1
SleighT:	ds.w	1
HudShown:	ds.l	2
HudMode:	ds.w	1
ScrPos:		ds.w	1
ScrSub:		ds.w	1
Fighter1:	ds.b	f_SIZE
Fighter2:	ds.b	f_SIZE
		even
; Projektile: aktiv.w x.l vx.l kind.w anim.w pad.w
		rsreset
p_on		rs.w	1
p_x		rs.l	1
p_vx		rs.l	1
p_kind		rs.w	1
p_anim		rs.w	1
p_SIZE		rs.b	0
Proj:		ds.b	p_SIZE*2
; Funken: zeit.w kind.w x.w y.w
Sparks:		ds.w	4*2
SparkN:		ds.w	1
Flakes:		ds.w	4*NFLAKES
FlakeOld:	ds.w	2*NFLAKES*2
RowTab:		ds.w	160
Con1Tab:	ds.w	288
WofTab:		ds.w	288
RevTab:		ds.b	256
LineBuf:	ds.b	40
		even
BssEnd:
CodeEnd:
