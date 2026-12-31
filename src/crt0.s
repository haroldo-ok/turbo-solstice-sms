	.module crt0
	.globl _main,_vbl,_music_tick,_nmi_flag,_irq_front,_irq_stage,_irq_r10,_irq_cnt,_irq_cram2
	.globl l__INITIALIZER,s__INITIALIZED,s__INITIALIZER
	.area _HEADER (ABS)
	.org 0
	di
	im 1
	ld sp,#0xdff0
	jp init
	.org 0x38
; ---- raster interrupt. HL' = next X-scroll value, B' = lines until the next special event ----
	ex af,af'
	exx
	in a,(0xbf)
	rlca
	jr c,frame
	ld a,(hl)
	out (0xbf),a
	ld a,#0x88
	out (0xbf),a
	inc hl
	dec b
	jr z,spec
	exx
	ex af,af'
	ei
	ret
frame:	jp frame2
spec:	jp spec2
	.org 0x66
	push af
	ld a,#1
	ld (_nmi_flag),a
	pop af
	retn
	.org 0x70
spec2:
	ld a,(_irq_stage)
	or a
	jr nz,stageb
	inc a
	ld (_irq_stage),a
	ld a,(_irq_r10)
	out (0xbf),a
	ld a,#0x8a
	out (0xbf),a
	ld a,(_irq_cnt)
	ld b,a
	exx
	ex af,af'
	push af
	push bc
	push de
	push hl
	push ix
	push iy
	call _music_tick
	pop iy
	pop ix
	pop hl
	pop de
	pop bc
	pop af
	ei
	ret
stageb:	; full screen: from here on every second line is enough
	ld a,(_irq_cram2+1)
	or a
	jr nz,stripe2
	inc a
	out (0xbf),a
	ld a,#0x8a
	out (0xbf),a
	ld b,#0xff
	exx
	ex af,af'
	ei
	ret
stripe2: ; split screen: second player's stripe colours
	ex de,hl
	ld a,#1
	out (0xbf),a
	ld a,#0xc0
	out (0xbf),a
	ld hl,(_irq_cram2)
	ld bc,#0x0cbe
	otir
	ex de,hl
	ld b,#0xff
	exx
	ex af,af'
	ei
	ret
frame2:
	exx
	ex af,af'
	push af
	push bc
	push de
	push hl
	push ix
	push iy
	ld a,(0xffff)
	push af
	call _vbl
	pop af
	ld (0xffff),a
	xor a
	ld (_irq_stage),a
	exx
	ld hl,(_irq_front)
	ld b,#1
	exx
	pop iy
	pop ix
	pop hl
	pop de
	pop bc
	pop af
	ei
	ret
init:
	xor a
	ld (0xfffc),a
	ld (0xfffd),a
	inc a
	ld (0xfffe),a
	inc a
	ld (0xffff),a
	ld hl,#0xc000
	ld de,#0xc001
	ld bc,#0x1fee
	ld (hl),#0
	ldir
	ld bc,#l__INITIALIZER
	ld a,b
	or c
	jr z,go
	ld de,#s__INITIALIZED
	ld hl,#s__INITIALIZER
	ldir
go:	call _main
	jr go
	.area _HOME
	.area _CODE
	.area _INITIALIZER
	.area _GSINIT
	.area _GSFINAL
	.area _DATA
	.area _INITIALIZED
	.area _BSEG
	.area _BSS
	.area _HEAP
