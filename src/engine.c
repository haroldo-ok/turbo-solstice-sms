/* TURBO SOLSTICE video engine.
   road shape  = pre-rendered straight strips (one per hill pose) streamed into a double-buffered tile set
   road bends  = X scroll rewritten by the line interrupt
   road motion = palette cycling, 60 times a second, inside the frame interrupt */
#include "mr.h"
#define PALN 896
volatile u8 nmi_flag,frames,ready,want[2],cur[2],irq_stage;
u16 irq_front,irq_cram2; u8 irq_r10,irq_cnt;
volatile u16 acc[2],spd[2],tk; u8 pal50; static u8 palc; u8 satpg=0xc6; static volatile u8 pscr,psat,psn; static u8 fscr;
u8 nviews,stripes[48],sn,hud[2][32]; volatile u8 huddirty;
u8 *back; u8 region[2],mtn[2];
u8 shake,nflash; volatile u8 flash; static u8 sky0,sky1; static u8 mode,nf,buf[2],stamp[2][2],flip,tabpose[2];
static u8 r10a,r2b; static u16 nt2; static u8 palbuf[32]; static volatile u8 palf;
static u8 jstate,jv,jn,jtodo,jrow,jrows,jnew[2],jnbuf[2],jbank; static const u8 *jsrc; static u16 jdst;
static volatile u8 sj_n; static u8 sj_bank; static const u8*sj_src; static u16 sj_dst;
static u8 carpose[2]; static u8 hudturn; static u8 sn_done;

void vreg(u16 r) __naked { (void)r; __asm
	ld a,l
	out (0xbf),a
	ld a,h
	or a,#0x80
	out (0xbf),a
	ret
__endasm; }
void vaddr(u16 a) __naked { (void)a; __asm
	ld a,l
	out (0xbf),a
	ld a,h
	or a,#0x40
	out (0xbf),a
	ret
__endasm; }
static void fillv(u8 v,u16 n) __naked { (void)v;(void)n; __asm
	; A = value, DE = count
	ld c,a
1$:	ld a,c
	out (0xbe),a
	dec de
	ld a,d
	or a,e
	jr nz,1$
	ret
__endasm; }
void vset(u16 a,u8 v,u16 n){ vaddr(a); fillv(v,n); }
static void sendv(const u8*s,u16 n) __naked { (void)s;(void)n; __asm
1$:	ld a,(hl)
	out (0xbe),a
	inc hl
	dec de
	ld a,d
	or a,e
	jr nz,1$
	ret
__endasm; }
void vcopy(const u8*s,u16 a,u16 n){ vaddr(a); sendv(s,n); }
static void outn12(const u8*s) __naked { (void)s; __asm
	ld bc,#0x0cbe
	otir
	ret
__endasm; }
/* 32 bytes at 16 cycles each: blanking only */
static void tile_fast(const u8*s) __naked { (void)s; __asm
	ld c,#0xbe
	.rept 32
	outi
	.endm
	ret
__endasm; }
/* 29 cycles each: safe while the display is drawing */
static void tile_slow(const u8*s) __naked { (void)s; __asm
	ld bc,#0x20be
1$:	outi
	nop
	jp nz,1$
	ret
__endasm; }
static void row_fast(const u8*s) __naked { (void)s; __asm
	ld c,#0xbe
	ld a,#2
	.rept 16
	outi
	out (0xbe),a
	.endm
	xor a
	.rept 16
	outi
	out (0xbe),a
	.endm
	ret
__endasm; }
static void hud_row(const u8*s) __naked { (void)s; __asm
	ld c,#0xbe
	xor a
	.rept 32
	outi
	out (0xbe),a
	.endm
	ret
__endasm; }
static void sat_up(u8 n,u8 pg) __naked { (void)n;(void)pg; __asm
	; A = sprites to send, L = page of the list
	ld h,l
	ld l,#0
	ld e,a
	xor a
	out (0xbf),a
	ld a,#0x7f
	out (0xbf),a
	ld c,#0xbe
	ld b,e
	inc b
1$:	outi
	jr nz,1$
	ld a,e
	or a
	ret z
	ld a,#0x80
	out (0xbf),a
	ld a,#0x7f
	out (0xbf),a
	ld l,#0x40
	ld b,e
	sla b
2$:	outi
	jr nz,2$
	ret
__endasm; }
static void job_view(u8 v){       /* start the tile upload of view v */
	u8 p=want[v]; const u8*s; u8 n;
	jv=v; jnew[v]=p; jnbuf[v]=buf[v]^1;
	if(nviews==1){ jbank=pose1_bank[p]; s=(const u8*)pose1_addr[p]; }
	else { jbank=pose2_bank[p]; s=(const u8*)pose2_addr[p]; }
	BANK2=jbank; n=s[0];
	if(nviews==1){ jsrc=s+1+112+128+224; jdst=jnbuf[v]?116*32:56*32; }
	else { jsrc=s+1+64+128+128; jdst=(u16)(v*2+jnbuf[v])*(44*32); }
	jn=n; jstate=1;
}
static void job_rows(u8 v){
	jv=v; jrow=0;
	if(nviews==1){ jrows=14; jsrc=T_NAME; jdst=10*64; }
	else { jrows=8; jsrc=T_NAME+((u16)v<<8); jdst=v?16*64:4*64; }
	if(nf) jdst+=0x3800; else jdst+=nt2; jstate=2;
	stamp[nf^1][v]=(jnew[v]<<1)|jnbuf[v];
}
/* half row -> full row: mirrored left half, right half, tile base added. A = base, DE = source, stack = rows */
static u8 nbase,nrows; static u8*nd; static const u8*ns;
static void unpack(void) __naked { __asm
	ld a,(_nbase)
	ld c,a
	ld a,(_nrows)
	ld b,a
	ld hl,(_ns)
	ld de,(_nd)
1$:	push bc
	ld a,e
	add a,#16
	ld e,a
	.rept 16
	ld a,(hl)
	inc hl
	add a,c
	ld (de),a
	inc e
	.endm
	push hl
	dec hl
	ld a,e
	sub a,#32
	ld e,a
	.rept 15
	ld a,(hl)
	dec hl
	add a,c
	ld (de),a
	inc de
	.endm
	ld a,(hl)
	add a,c
	ld (de),a
	ld a,e
	add a,#17
	ld e,a
	jr nc,2$
	inc d
2$:	pop hl
	pop bc
	dec b
	jp nz,1$
	ret
__endasm; }
void want_pose(u8 v,u8 p){       /* ask for a road shape; ignored while an upload is running */
	if(want[v]==p||jstate||flip) return;
	if(nviews==2&&want[v^1]!=cur[v^1]) return;
	nd=T_NAME;
	if(nviews==1){ BANK2=pose1_bank[p]; ns=(const u8*)pose1_addr[p]+241; nrows=14; nbase=buf[0]?56:116; }
	else { BANK2=pose2_bank[p]; ns=(const u8*)pose2_addr[p]+193; nrows=8; nbase=(u8)(v*2+(buf[v]^1))*44; if(v) nd+=256; }
	unpack(); want[v]=p;
}
static void job(void){
	u8 l;
	for(;;){
		l=VCNT;
		if(jstate==0){
			if(sj_n==0){
				if(flip) return;
				jtodo=0;
				if(want[0]!=cur[0]) jtodo=1;
				if(nviews==2&&want[1]!=cur[1]) jtodo|=2;
				if(!jtodo) return;
				jnew[0]=cur[0]; jnew[1]=cur[1]; jnbuf[0]=buf[0]; jnbuf[1]=buf[1];
				job_view((jtodo&1)?0:1);
				continue;            /* setting up took a while: look at the beam again */
			}
		}
		if(l<192){
			if(nviews==1){ if(l>32) return; } else if(l>1) return;
			if(sj_n){ BANK2=sj_bank; vaddr(sj_dst); tile_slow(sj_src); sj_src+=32; sj_dst+=32; sj_n--; continue; }
			if(jstate==1&&jn){ BANK2=jbank; vaddr(jdst); tile_slow(jsrc); jsrc+=32; jdst+=32; jn--; }
			else if(jstate==2) return;
		} else {
			if(l>=251) continue;
			if(sj_n){ BANK2=sj_bank; vaddr(sj_dst); tile_fast(sj_src); sj_src+=32; sj_dst+=32; sj_n--; continue; }
			BANK2=jbank;
			if(jstate==1){ if(jn){ vaddr(jdst); tile_fast(jsrc); jsrc+=32; jdst+=32; jn--; } }
			else { vaddr(jdst); row_fast(jsrc); jsrc+=32; jdst+=64; jrow++; }
		}
		if(jstate==1&&!jn){
			if(jv==0&&(jtodo&2)) job_view(1);
			else job_rows(0);
		} else if(jstate==2&&jrow==jrows){
			if(nviews==2&&jv==0&&stamp[nf^1][1]!=(u8)((jnew[1]<<1)|jnbuf[1])) job_rows(1);
			else { jstate=0; flip=1; return; }
		}
	}
}
static u8 skyn,skyceil,skybank,ceilrow[32]; static const u8*skysrc;
static void sky_row(const u8*s) __naked { (void)s; __asm
	ld c,#0xbe
	ld a,#8
	.rept 32
	outi
	out (0xbe),a
	.endm
	ret
__endasm; }
void ceiling(u8 on){ while(skyn); skyceil=on; skyn=nviews==1?14:12; }
void vbl(void){
	u8 h,f2;
	frames++; tk++; f2=0;
	if(pal50&&++palc==5){ palc=0; tk++; f2=1; }       /* 50 Hz consoles run six ticks in five frames */
	if(!mode){ music_tick(); if(f2) music_tick(); return; }
	if(f2) music_tick();
	acc[0]+=spd[0]; if(f2) acc[0]+=spd[0];
	if(palf){ const u8*q=palbuf; VDPC=0; VDPC=0xc0; for(h=0;h<32;h++) VDPD=*q++; palf=0; }
	h=(u8)(acc[0]>>8)&3;
	VDPC=1; VDPC=0xc0; outn12(stripes+h*12);
	if(nflash){ h=(frames&8)?0x3f:0x0f; VDPC=5; VDPC=0xc0; VDPD=h; VDPD=h; VDPD=h; VDPD=h; }       /* nitro: the kerbs light up */
	if(shake){ shake--; VDPC=shake?((frames&2)?222:0):0; VDPC=0x89; }
	if(nviews==2){ acc[1]+=spd[1]; if(f2) acc[1]+=spd[1]; h=(u8)(acc[1]>>8)&3; irq_cram2=(u16)(stripes+h*12); }
	if(flash){ flash--; h=flash>1?63:sky0; VDPC=0; VDPC=0xc0; VDPD=h; VDPC=30; VDPC=0xc0; VDPD=flash>1?63:sky1; }
	if(flip){ nf^=1; VDPC=nf?r2b:0xff; VDPC=0x82; cur[0]=jnew[0]; cur[1]=jnew[1]; buf[0]=jnbuf[0]; buf[1]=jnbuf[1]; flip=0; }
	if(ready){ sat_up(psn,psat); fscr=pscr; irq_front=(u16)fscr<<8; ready=0; }
	VDPC=r10a; VDPC=0x8a; h=nviews==1?*(const u8*)irq_front:0; VDPC=h; VDPC=0x88;   /* skyline; full screen locks the top two rows, split screen starts scrolling at line 8 */
	if(huddirty){
		hudturn=(hudturn+1)&3;
		if(huddirty&(1<<hudturn)){
			h=hudturn&1; vaddr((hudturn&2?nt2:0x3800)+(h&&nviews==2?12*64:h*64)); hud_row(hud[h]); huddirty&=~(1<<hudturn);
		}
	}
	if(skyn){
		u8 k=--skyn,c=k>>1; u16 a=(k&1)?nt2:0x3800; const u8*q;
		if(nviews==1){ a+=(u16)(3+c)<<6; q=skysrc+((u16)c<<5); } else { a+=(u16)((c>2?10:1)+c)<<6; q=skysrc+((u16)(4+(c>2?c-3:c))<<5); }
		if(skyceil){ for(c=0;c<32;c++) ceilrow[c]=255; q=ceilrow; } else BANK2=skybank;
		vaddr(a); sky_row(q);
	}
	job();
}
/* hand the finished picture to the interrupt and start the next one at once: one shown, one waiting, one in the making */
void publish(void){
	u8 b=(u8)((u16)back>>8);
	while(ready);
	pscr=b; psat=satpg; psn=sn; ready=1; satpg^=0xc6^0xd7;
	DI; b=(fscr!=0xc4&&pscr!=0xc4)?0xc4:(fscr!=0xc5&&pscr!=0xc5)?0xc5:0xd8; EI;
	back=(u8*)((u16)b<<8);
}
void sprites_begin(void){ sn=0; }
u16 paln;
void detect_pal(void){ u8 f; paln=0; wait_frame(); f=frames; while(f==frames) paln++; pal50=paln>PALN; }
void wait_frame(void){ u8 f=frames; while(f==frames); }
void screen_off(void){ DI; vreg(0x0180|0x20); EI; }
void screen_on(void){ wait_frame(); DI; vreg(0x01e2); EI; }
void copyb(u8*d,const u8*s,u16 n) __naked { (void)d;(void)s;(void)n; __asm
	; HL=d DE=s stack=n
	ex de,hl
	pop iy
	pop bc
	ldir
	jp (iy)
__endasm; }
u8 onc_slot; stage stg; u8 slot_t[4][4],slot_c[4][4],nslots,ryaw; static u8 smodel[4],ybusy,stno,cy;
void stage_info(u8 n){ BANK2=stage_bank[n]; copyb((u8*)&stg,(const u8*)stage_addr[n],32); }
/* light 0..3: colours of the sky, ground and scenery as the race goes on */
void set_light(u8 q){
	const u8*p; while(palf); BANK2=stage_bank[stno]; p=(const u8*)stage_addr[stno]+32+(q<<6)+(q<<4);
	copyb(palbuf,p,32); copyb(stripes,p+32,48); sky0=palbuf[0]; sky1=palbuf[30]; palf=1;
}
void tunnel_light(void){ while(palf); BANK2=TUNNEL_BANK; copyb(palbuf+16,TUNNEL,16); copyb(stripes,TUNNEL+16,48); BANK2=TUNNEL_BG_BANK; copyb(palbuf,TUNNEL_BG,16); sky0=0; sky1=0; palf=1; }
/* rival art: 4 tiles (16 px), 6 tiles (24 px), then 8 or 16 tiles (32 px) for each of three headings */
static void rival_art(u8 s,u8 yaw){
	u8 m=smodel[s],n=m<4?26:18; const u8*p=(const u8*)riv_addr[m]; while(yaw--) p+=(u16)n<<5;
	sj_src=p; sj_bank=riv_bank[m]; sj_dst=(256+(u16)slot_t[s][1])<<5; sj_n=n;
}
void rival_yaw(void){           /* turn the whole field into the bend, one model per call */
	if(ybusy==0){ if(cy==ryaw) return; cy=ryaw; ybusy=nslots; }
	if(sj_n) return;
	rival_art(--ybusy,cy);
}
static void setslot(u8 s,u8 m,u8 t){
	smodel[s]=m; slot_t[s][0]=(s&1)?76:20; slot_c[s][0]=0x11; slot_t[s][1]=t; slot_c[s][1]=0x12; slot_t[s][2]=t+4; slot_c[s][2]=0x13; slot_t[s][3]=t+10; slot_c[s][3]=m<4?0x24:0x14;
	rival_art(s,1); BANK2=sj_bank; vcopy(sj_src,sj_dst,(u16)sj_n<<5); sj_n=0;
}
void race_video(u8 st,u8 c0,u8 c1){
	u8 i,j; const u8*m; u16 a;
	mode=0; wait_frame(); DI; palf=0; sj_n=0; stno=st;
	vreg(0x0180|0x22); vreg(0x0026); vreg(0x02ff); vreg(0x05ff); vreg(0x06ff); vreg(0x0701); vreg(0x0900);  /* sprites use tiles 256-511 */
	vset(0,0,0x3f00); vset(0x3f00,0xd0,64);
	if(nviews==1){ nt2=0; r2b=0xf1; } else { nt2=0x3000; r2b=0xfd; }
	BANK2=stage_bank[st]; m=(const u8*)stage_addr[st]+32;
	VDPC=0; VDPC=0xc0; for(i=0;i<32;i++) VDPD=m[i];
	sky0=m[0]; sky1=m[30]; flash=0; copyb(stripes,m+32,48); m+=320;
	for(j=0;j<2;j++){               /* skyline */
		u16 nt=j?nt2:0x3800; const u8*q;
		if(nviews==1){
			vaddr(nt); for(a=0;a<96;a++){ VDPD=211; VDPD=8; }
			q=m; for(a=0;a<224;a++){ VDPD=*q++; VDPD=8; }
		} else for(i=0;i<2;i++){
			q=m+4*32; vaddr(nt+(i?12*64:0)); for(a=0;a<32;a++){ VDPD=211; VDPD=8; }
			for(a=0;a<96;a++){ VDPD=*q++; VDPD=8; }
		}
	}
	skysrc=m; skybank=stage_bank[st]; skyn=0;
	vaddr(0x3800+24*64); for(a=0;a<128;a++){ VDPD=211; VDPD=8; } vaddr(nt2+24*64); for(a=0;a<128;a++){ VDPD=211; VDPD=8; }
	shake=0; nflash=0;
	m+=224; vcopy(m,211*32,42*32); m+=42*32; BANK2=CEIL_BANK; vcopy(CEIL,255*32,32); vcopy(CEIL+32,253*32,64); BANK2=stage_bank[st];
	if(nviews==1) vcopy(m,(256+48)*32,56*32);
	else { vcopy(m,(256+48)*32,10*32); vcopy(m+28*32,(256+76)*32,10*32); }
	vcopy(m+56*32,(256+122)*32,6*32);           /* obstacle */
	BANK2=ZD_BANK; copyb(zd_near,ZD,512);
	BANK2=RFONT_BANK; vcopy(RFONT,176*32,RFONT_TILES*32);
	BANK2=ITEMS_BANK; vcopy(ITEMS,(256+104)*32,14*32); BANK2=PATCH_BANK; vcopy(PATCH+(u16)((stg.pad_&64)?3:stg.surf==3?1:stg.surf==2?2:0)*128,(256+118)*32,128);
	BANK2=GANTRY_BANK; vcopy(GANTRY,(nviews==1?256+182:256+16)*32,64);
	BANK2=FAR_BANK; vcopy(FAR,(256+20)*32,64);
	i=st*5+(crs.v[C_SEED]&3);
	/* second distant car, for half of the field */
	BANK2=FAR_BANK; vcopy(FAR+64,(256+76)*32,64);
	if(nviews==1){ nslots=4; setslot(0,boss?14+boss:i&3,22); setslot(1,4+(i&7),128); setslot(2,4+((i+3)&7),146); onc_slot=(stg.pad_&8)&&!trial?3:0; setslot(3,onc_slot?12+st%3:4+((i+6)&7),164); }
	else { onc_slot=0; nslots=3; setslot(0,boss?14+boss:i&3,22); setslot(1,4+(i&7),58); setslot(2,4+((i+3)&7),86); }
	if(nviews==1&&crs.v[C_VAR]==2&&!trial){ lmk=1; nslots=2; BANK2=lmark_bank[st>>2]; vcopy((const u8*)lmark_addr[st>>2],(256+146)*32,34*32); } else lmk=0;
	ryaw=1; ybusy=0; cy=1;
	/* tiles 184 flame, 186 small fuel can, 188 tyre smoke (or the weather, on wet and snowy roads), 190 small nitro */
	BANK2=FX_BANK; vcopy(FX,440*32,64); vcopy(FX+(stg.wx?(4+(u16)stg.wx*2)*32:4*32),444*32,64);
	BANK2=SMALL_BANK; vcopy(SMALL,442*32,64); vcopy(SMALL+64,446*32,64);
	if(nviews==1){ BANK2=car1_bank[c0]; vcopy((const u8*)car1_addr[c0]+1280,256*32,640); region[0]=80; r10a=39; irq_r10=0; irq_cnt=55; }
	else { BANK2=car2_bank[c0]; vcopy((const u8*)car2_addr[c0]+512,256*32,256); BANK2=car2_bank[c1]; vcopy((const u8*)car2_addr[c1]+512,264*32,256); region[0]=32; region[1]=128; r10a=7; irq_r10=1; irq_cnt=42; }
	carpose[0]=carpose[1]=2;
	cur[0]=cur[1]=255; want[0]=want[1]=255; buf[0]=buf[1]=0; nf=0; stamp[0][0]=stamp[0][1]=stamp[1][0]=stamp[1][1]=255; tabpose[0]=tabpose[1]=255;
	jstate=0; flip=0; sj_n=0; ready=0; sn=0; satY[0]=0xd0; back=T_SCR; fscr=0xc5; pscr=0xc5; satpg=0xc6; irq_front=(u16)(T_SCR+256);
	for(i=0;;i++){ T_SCR[i]=0; T_SCR[256+i]=0; T_SCR3[i]=0; if(i==255) break; }
	for(i=0;i<32;i++) hud[0][i]=hud[1][i]=176;
	huddirty=15; irq_cram2=nviews==2?(u16)stripes:0; acc[0]=acc[1]=0; spd[0]=spd[1]=0;
	EI;
}
void race_video_on(void){ wait_frame(); want_pose(0,0); DI; mode=1; EI; while(cur[0]); if(nviews==2){ while(jstate||flip); want_pose(1,0); } while(cur[0]!=want[0]||(nviews==2&&cur[1]!=want[1])) ; while(huddirty); wait_frame(); DI; vreg(0x01e2); vreg(nviews==1?0x0076:0x0036); EI; }
void race_video_off(void){ wait_frame(); DI; mode=0; vreg(0x0026); vreg(0x01a0); vreg(0x02ff); vreg(0x0800); vreg(0x0aff); EI; }
void set_car_pose(u8 v,u8 car,u8 pose){
	if(carpose[v]==pose||sj_n) return;
	carpose[v]=pose;
	if(nviews==1){ sj_bank=car1_bank[car]; sj_src=(const u8*)car1_addr[car]+(u16)pose*640; sj_dst=256*32; sj_n=20; }
	else { sj_bank=car2_bank[car]; sj_src=(const u8*)car2_addr[car]+((u16)pose<<8); sj_dst=v?264*32:256*32; sj_n=8; }
}
/* ---------------------------------------------------------------- per-line scroll */
static u8 ck[2][3],lk[2],cm_top;
#define ROWA(v) ((u8*)((v)?0xc800:0xc700))      /* page aligned: 128 low bytes, 128 high bytes */
/* T_CURVE[i] = clamp(A[i] +- B[i]). neg: bit7 = subtract, bit0 = view. b = page aligned ROM row */
static void curve_mix(u8 neg,const u8*b) __naked { (void)neg;(void)b; __asm
	ld h,d
	push af
	ld a,(_cm_top)
	ld l,a
	ld e,a
	pop af
	ld b,#0
	ld d,#0xc7
	rra
	jr nc,1$
	ld b,#0x80
	ld d,#0xc8
1$:	rla
	bit 7,a
	jp nz,cs1
ca1:	ld a,(de)
	add a,(hl)
	ld c,a
	set 7,e
	set 7,l
	ld a,(de)
	adc a,(hl)
	res 7,l
	jr z,ca2
	inc a
	jr z,ca3
	rla
	ld c,#-112
	jr c,ca4
ca5:	ld c,#112
	jr ca4
ca2:	ld a,c
	cp a,#112
	jr nc,ca5
	jr ca4
ca3:	ld a,c
	cp a,#-112
	jr nc,ca4
	ld c,#-112
ca4:	ld a,l
	or a,b
	ld e,a
	ld d,#0xc0
	ld a,c
	ld (de),a
	ld a,b
	rlca
	add a,#0xc7
	ld d,a
	dec l
	ld e,l
	jp nz,ca1
	ret
cs1:	ld a,(de)
	sub a,(hl)
	ld c,a
	set 7,e
	set 7,l
	ld a,(de)
	sbc a,(hl)
	res 7,l
	jr z,cs2
	inc a
	jr z,cs3
	rla
	ld c,#-112
	jr c,cs4
cs5:	ld c,#112
	jr cs4
cs2:	ld a,c
	cp a,#112
	jr nc,cs5
	jr cs4
cs3:	ld a,c
	cp a,#-112
	jr nc,cs4
	ld c,#-112
cs4:	ld a,l
	or a,b
	ld e,a
	ld d,#0xc0
	ld a,c
	ld (de),a
	ld a,b
	rlca
	add a,#0xc7
	ld d,a
	dec l
	ld e,l
	jp nz,cs1
	ret
__endasm; }
/* 8x8 -> 16 unsigned */
u16 mul8(u8 a,u8 b) __naked { (void)a;(void)b; __asm
	ld h,a
	ld e,l
	ld d,#0
	ld l,d
	.rept 8
	add hl,hl
	jr nc,.+3
	add hl,de
	.endm
	ex de,hl
	ret
__endasm; }
static void scroll1(u8*d) __naked { (void)d; __asm
	ex de,hl
	ld bc,#_T_DL
	ld iy,#56
1$:	ld a,(bc)
	inc c
	ld l,a
	ld h,#>_T_CURVE
	ld a,(hl)
	inc h
	add a,(hl)
	ld (de),a
	inc e
	.db 0xfd
	dec l
	jr nz,1$
	ld iy,#28
2$:	ld a,(bc)
	inc c
	inc c
	ld l,a
	ld h,#>_T_CURVE
	ld a,(hl)
	inc h
	add a,(hl)
	ld (de),a
	inc e
	.db 0xfd
	dec l
	jr nz,2$
	ret
__endasm; }
static void scroll2(u8*d,u8*dl) __naked { (void)d;(void)dl; __asm
	; every second line, 32 entries. dl in page T_DL, +128 for player 2
	ld b,d
	ld c,e
	ex de,hl
	ld a,c
	and a,#0x80
	.db 0xfd
	ld h,a
	.db 0xfd
	ld l,#32
1$:	ld a,(bc)
	inc c
	inc c
	.db 0xfd
	or a,h
	ld l,a
	ld h,#>_T_CURVE
	ld a,(hl)
	inc h
	add a,(hl)
	ld (de),a
	inc e
	.db 0xfd
	dec l
	jr nz,1$
	ret
__endasm; }
void build_view(u8 v,u8 c0,u8 delta,u8 z0,u8 latrow){
	/* c0, delta: 0..12 magnitude, bit7 = left. z0: distance step of the change */
	u8 o=v?128:0,p,i; static u8 ca[2]; /* 0 = straight, tables start cleared */ const u8*s; u8*d;
	p=cur[v];
	if(p!=tabpose[v]){
		tabpose[v]=p;
		if(nviews==1){ BANK2=pose1_bank[p]; s=(const u8*)pose1_addr[p]+1; copyb(T_DL,s,112); copyb(T_YO,s+112,128); }
		else { BANK2=pose2_bank[p]; s=(const u8*)pose2_addr[p]+1; copyb(T_DL+o,s,64); copyb(T_YO+o,s+64,128); }
	}
	if(ck[v][0]!=c0||ck[v][1]!=delta||ck[v][2]!=z0||tabpose[v]==255){
		/* only distances beyond the start of the next bend can differ from last time */
		cm_top=104;
		if(ck[v][0]==c0&&ck[v][1]==delta&&z0<ck[v][2]){ u16 q=mul8(z0,80); cm_top=(q<512?zd_near[(u8)(q>>1)]:zd_far[(u8)(q>>4)])+2; if(cm_top>104) cm_top=104; }
		ck[v][0]=c0; ck[v][1]=delta; ck[v][2]=z0;
		p=c0&15;
		if(ca[v]!=c0){
			u8*w=ROWA(v); ca[v]=c0;
			if(p){ BANK2=curve_bank[p-1]; copyb(w,(const u8*)curve_addr[p-1],256);
				if(c0&128) for(i=0;i<106;i++){ u16 q=-(w[i]|((u16)w[i+128]<<8)); w[i]=(u8)q; w[i+128]=q>>8; } }
			else for(i=0;;i++){ w[i]=0; if(i==255) break; }
		}
		p=delta&15; i=(delta&128)|v;
		if(p){ BANK2=curve_bank[p-1]; curve_mix(i,(const u8*)curve_addr[p-1]+((u16)z0<<8)); }
		else { BANK2=curve_bank[0]; curve_mix(v,(const u8*)curve_addr[0]+(31u<<8)); }
	}
	if(lk[v]!=latrow){ lk[v]=latrow; BANK2=LAT_BANK; copyb((u8*)T_LAT+o,LAT+((u16)latrow<<7),108); }
	if(nviews==1){ back[0]=mtn[0]; scroll1(back+1); }
	else if(v==0){ for(i=0;i<9;i++) back[i]=mtn[0]; scroll2(back+9,T_DL); }
	else { d=back+41; for(i=0;i<5;i++) *d++=0; for(i=0;i<11;i++) *d++=mtn[1]; scroll2(back+57,T_DL+128); }
}
/* ---------------------------------------------------------------- sprites: cr = columns | rows<<4, y = top line, 8x16 cells */
static u8 st,sx,sl;
static void sprrow(u8 y) __naked { (void)y; __asm
	; A = SAT y. draws _sl columns from _sx with tile _st: first all the heights, then the x and tile pairs
	ld c,a
	ld hl,#_sl
	ld b,(hl)
	ld a,(_satpg)
	ld h,a
	ld a,(_sn)
	ld l,a
	add a,b
	cp a,#64
	jr c,1$
	ld a,#63           ; list full: only as many as fit
	sub a,l
	ret z
	ret c
	ld b,a
	ld a,#63
1$:	ld (_sn),a
	ld e,l
	ld d,b
2$:	ld (hl),c
	inc l
	djnz 2$
	ld b,d
	ld a,e
	add a,a
	add a,#0x40
	ld l,a
	ld a,(_st)
	ld e,a
	ld a,(_sx)
3$:	ld (hl),a
	inc l
	ld (hl),e
	inc l
	inc e
	inc e
	add a,#8
	djnz 3$
	ret
__endasm; }
void spr(s16 x,s16 y,u8 tile,u8 cr){      /* cr = columns | rows<<4 */
	u8 c=cr&15,w=c,t;
	if((u8)(x>>8)){ if(x>=0||x<=-40) return; }
	if((u8)(y>>8)){ if(y>=0||y<-15) return; }
	t=(u8)x;
	if(x<0){ do{ t+=8; tile+=2; if(!--w) return; }while(t&128); }
	else { u8 r=((u8)(255-t)>>3)+1; if(w>r) w=r; }
	sx=t; sl=w; st=tile; t=(u8)y-1; cr>>=4; c<<=1;
	do{ if((t<192||t>=240)&&t!=0xd0) sprrow(t); if(t>=176&&t<240) return; st+=c; t+=16; }while(--cr);
}
u8 pad(u8 p){ u8 a=~JOYA; if(!p) return a&63; return (a>>6)|(((~JOYB)&15)<<2); }
/* ---- perspective: HL = distance ahead of the camera, pj_x = lateral (64 = kerb). Result in pz_x, pz_y, pz_i; returns 0 if hidden */
s8 pj_x; u8 pj_v,pj_r,pz_y,pz_i; s16 pz_x;
u8 project(u16 z) __naked { (void)z; __asm
	ld a,h
	cp a,#0x0a
	jr nc,prj
	cp a,#2
	jr nc,pr1
	rra
	ld a,l
	rra
	ld c,a
	ld b,#0
	ld hl,#_zd_near
	jr pr2
pr1:	add hl,hl
	add hl,hl
	add hl,hl
	add hl,hl
	ld c,h
	ld b,#0
	ld hl,#_zd_far
pr2:	add hl,bc
	ld a,(hl)
	cp a,#105
	jr nc,prj
	cp a,#4
	jr c,prj
	ld (_pz_i),a
	ld e,a
	ld a,(_pj_v)
	or a,e
	ld l,a
	ld h,#>_T_YO
	ld a,(hl)
	or a,a
	jr nz,pr3
prj:	xor a,a
	ret
pr3:	ld c,a
	ld a,(_pj_x)
	ld b,a
	or a,a
	jp p,pr4
	neg
pr4:	ld h,a
	xor a,a
	ld l,a
	ld d,a
	.rept 8
	add hl,hl
	jr nc,.+3
	add hl,de
	.endm
	ld a,(_nviews)
	dec a
	jr nz,pr5
	add hl,hl
	add hl,hl
	ld a,h
	rrca
	rrca
	rrca
	and a,#0x1f
	ld e,a
	ld a,h
	sub a,e
	ld e,a
	ld a,c
	cp a,#112
	jr c,pra
	ld a,#112
pra:	cp a,#57
	jr c,pr6
	add a,#57
	srl a
	jr pr6
pr5:	ld d,h
	ld e,l
	srl d
	rr e             ; m/2
	add hl,hl
	add hl,de
	srl d
	rr e
	srl d
	rr e
	add hl,de        ; 2.625 m
	ld e,h
	ld a,c
	dec a
	srl a
	cp a,#31
	jr c,pr7
	ld a,#31
pr7:	add a,#9
	ld l,a
	ld a,(_pj_v)
	or a,a
	ld a,l
	jr z,pr6
	add a,#48
pr6:	ld l,a
	ld a,(_back+1)
	ld h,a
	ld a,(hl)
	add a,#128
	ld l,a
	ld h,#0
	ld d,h
	bit 7,b
	jr nz,pr8
	add hl,de
	jr pr9
pr8:	or a,a
	sbc hl,de
pr9:	ld (_pz_x),hl
	ld a,(_pj_r)
	add a,c
	ld (_pz_y),a
	ld a,#1
	ret
__endasm; }
/* sprite block centred on pz_x with its foot on pz_y. A = tile, L = columns | rows<<4 */
void put(u8 tile,u8 cr) __naked { (void)tile;(void)cr; __asm
	ld (_st),a
	ld a,l
	and a,#15
	ld b,a           ; columns
	add a,a
	ld c,a           ; tiles per row
	add a,a
	ld e,a           ; half width
	ld a,l
	and a,#0xf0
	ld d,a           ; height
	push de
	ld d,#0
	ld hl,(_pz_x)
	or a,a
	sbc hl,de
	pop de
	ld a,h
	or a,a
	jr z,pt2
	inc a
	jr nz,ptx
	; left edge: drop columns
	ld a,(_st)
	ld h,a
pt1:	inc h
	inc h
	dec b
	jr z,ptx
	ld a,l
	add a,#8
	ld l,a
	jr nc,pt1
	ld a,h
	ld (_st),a
	jr pt3
pt2:	ld a,l
	cpl
	rrca
	rrca
	rrca
	and a,#0x1f
	inc a
	cp a,b
	jr nc,pt3
	ld b,a
pt3:	ld a,l
	ld (_sx),a
	ld a,b
	ld (_sl),a
	ld a,(_pz_y)
	sub a,d
	dec a            ; SAT y of the top row
pt4:	cp a,#192
	jr nc,ptx
	push bc
	push de
	push af
	call _sprrow
	pop af
	pop de
	pop bc
	ld e,a
	ld a,(_st)
	add a,c
	ld (_st),a
	ld a,e
	add a,#16
	ld e,a
	ld a,d
	sub a,#16
	ld d,a
	ld a,e
	jr nz,pt4
ptx:	ret
__endasm; }
u16 seed=0x1d3b;
void srnd(u16 s){ seed=s?s:0x5a5a; }
u16 rnd(void){ seed^=seed<<7; seed^=seed>>9; seed^=seed<<8; return seed; }
/* ---------------------------------------------------------------- music + sound effects: small delta streams */
static const u8*mp,*mq,*mpe,*mqe,*mpr,*mqr,*mp0,*mq0; static u8 mbank,qbank,mwait,qwait,chain; static volatile u8 mon;
static const u8*xp; static u8 xbank,xwait; static volatile u8 xon;
static u8 sh2[3],sh3[2],sh1[3]; u8 opt_music=1,opt_eng=1,opt_man; volatile u8 eng_on,eng_vol; volatile u16 eng_per; static u8 ephase;
u8 sfx_busy(void){ return xon; }
void psg_quiet(void){ PSG=0x9f; PSG=0xbf; PSG=0xdf; PSG=0xff; }
/* song number, from 1: its melody and its backing are packed separately and may sit in different banks */
static void song_at(u8 n){ mwait=qwait=0; mpe=mqe=0; if(!n) return; n--; mbank=song_mel_bank[n]; mp=mp0=(const u8*)song_mel_addr[n]; qbank=song_bak_bank[n]; mq=mq0=(const u8*)song_bak_addr[n]; }
void play_song(u8 n){ DI; mon=0; xon=0; psg_quiet(); song_at(n); chain=0; eng_on=0; sh1[0]=0xa0; sh1[1]=0; sh1[2]=0xbf; sh2[0]=0xc0; sh2[1]=0; sh2[2]=0xdf; sh3[0]=0xe4; sh3[1]=0xff; mon=(n&&opt_music)?1:0; EI; }
void music_hold(u8 on){ DI; if(on){ mon<<=1; psg_quiet(); } else mon>>=1; EI; }
void ck_reset(u8 v){ ck[v][0]=255; lk[v]=255; }
void play_sfx(u8 n){ DI; xbank=sfx_bank[n]; xp=(const u8*)sfx_addr[n]; xwait=0; xon=1; EI; }
void music_tick(void){
	u8 f,keep=BANK2;
	if(mon&1){
		if(chain){ chain=0; song_at(SONG_RESULT); }        /* a fanfare is over: on to the results tune */
		BANK2=mbank;
		if(mwait) mwait--;
		else {                                       /* melody: channel 0 */
			const u8*p=mp;
			for(;;){
				if(p==mpe){ p=mpr; mpe=0; }
				f=*p++;
				if(f){ if(f&1){ PSG=*p++; PSG=*p++; } if(f&16) PSG=*p++; break; }
				f=*p++;
				if(f==251){ mpr=p+3; mpe=*(const u8**)p; f=p[2]; p=mpe; mpe+=f; }
				else if(!f) p=mp0;
				else { if(f==254){ chain=1; f=1; } mwait=f-1; break; }
			}
			mp=p;
		}
		BANK2=qbank;
		if(qwait) qwait--;
		else {                                       /* backing: channels 1 to 3 */
			const u8*p=mq;
			for(;;){
				if(p==mqe){ p=mqr; mqe=0; }
				f=*p++;
				if(f){
					if(f&2){ sh1[0]=*p++; sh1[1]=*p++; if(!eng_on){ PSG=sh1[0]; PSG=sh1[1]; } }
					if(f&4){ sh2[0]=*p++; sh2[1]=*p++; if(!xon){ PSG=sh2[0]; PSG=sh2[1]; } }
					if(f&8){ sh3[0]=*p++; if(!xon) PSG=sh3[0]; }
					if(f&32){ sh1[2]=*p++; if(!eng_on) PSG=sh1[2]; }
					if(f&64){ sh2[2]=*p++; if(!xon) PSG=sh2[2]; }
					if(f&128){ sh3[1]=*p++; if(!xon) PSG=sh3[1]; }
					break;
				}
				f=*p++;
				if(f==251){ mqr=p+3; mqe=*(const u8**)p; f=p[2]; p=mqe; mqe+=f; }
				else if(!f) p=mq0;
				else { if(f==254) f=1; qwait=f-1; break; }
			}
			mq=p;
		}
	}
	if(eng_on){
		ephase^=1;
		if(ephase||!(mon&1)){ u16 q=eng_per; PSG=0xa0|((u8)q&15); PSG=(u8)(q>>4); PSG=0xb0|eng_vol; }
		else { PSG=sh1[0]; PSG=sh1[1]; PSG=sh1[2]; }
	}
	if(xon){
		if(xwait) xwait--;
		else {
			BANK2=xbank; f=*xp++;
			if(!f){
				f=*xp++;
				if(!f){ xon=0; if(mon){ PSG=sh2[0]; PSG=sh2[1]; PSG=sh2[2]; PSG=sh3[0]; PSG=sh3[1]; } else psg_quiet(); }
				else xwait=f-1;
			} else {
				if(f&4){ PSG=*xp++; PSG=*xp++; }
				if(f&8) PSG=*xp++;
				if(f&64) PSG=*xp++;
				if(f&128) PSG=*xp++;
			}
		}
	}
	BANK2=keep;
}

/* ---------------------------------------------------------------- program overlays
   slot 1 holds: bank 1 race, bank 2 menus, bank 3 course generator, race helpers and the second half of the menus */
/*                         top acc grip fuel nitro */
const u8 car_stat[10][5]={{4,4,4,4,4},{5,3,3,5,4},{3,6,5,3,5},{6,4,2,5,3},{4,6,6,2,5},{7,5,4,4,5},{5,5,5,5,4},{8,3,3,6,4},{5,7,7,3,6},{8,7,6,5,7}};
const u8 cmax[C_N]={1,7,7,7,7,7,7,7,3,7,7,255,3};
#define IN(b,call) { u8 k_=BANK1; BANK1=b; call; BANK1=k_; }
void x_build(void); void x_encode(u8*s); u8 x_decode(const u8*s); void x_pack(u8*b); void x_unpack(const u8*b); void x_preset(u8 l,u8 i);
void track_build(void) IN(3,x_build())
void course_encode(u8*s) IN(3,x_encode(s))
u8 course_decode(const u8*s){ u8 r; IN(3,r=x_decode(s)) return r; }
void course_pack(u8*b) IN(3,x_pack(b))
void course_unpack(const u8*b) IN(3,x_unpack(b))
void course_preset(u8 l,u8 i) IN(3,x_preset(l,i))
void race(void) IN(1,race_main())
void main(void){ BANK1=2; ui_main(); }
/* race helpers in bank 3 */
void x_hud(u8 v); u8 x_auto(u8 v); void x_minds(u8 n,u16 d); void x_bump(u8 n);
void hud_draw(u8 v) IN(3,x_hud(v))
u8 autopilot(u8 v){ u8 r; IN(3,r=x_auto(v)) return r; }
void minds(u8 n,u16 d) IN(3,x_minds(n,d))
void bump(u8 n) IN(3,x_bump(n))
const u16 gtop_[6]={0,95,155,210,262,999};
void x_drive1(u8 n); void drive1(u8 n) IN(2,x_drive1(n))
void x_own1(void); void own_car1(void) IN(2,x_own1())
void crash(u8 v,u16 to); void crash1(u8 v,u16 to) IN(1,crash(v,to))
void stand(void); void stand1(void) IN(1,stand())
void x_hazards(u8 n,u16 d); void hazards(u8 n,u16 d) IN(3,x_hazards(n,d))
/* menus: bank 2 calls into 3 and back. text that crosses over is copied to RAM first */
static char strbuf[34];
static const char*keep(const char*s){ char*d=strbuf; while(*s) *d++=*s++; *d=0; return strbuf; }
u8 x_garage(u8 p); void x_intro(const char*n,u8 k); void x_run(void); void x_forge(void); void x_lists(void); void x_options(void); void x_ending(void);
u8 garage(u8 p){ u8 r; IN(2,r=x_garage(p)) return r; }
void intro(const char*n,u8 k){ n=keep(n); IN(2,x_intro(n,k)) }
void run(void) IN(2,x_run())
void forge(void) IN(3,x_forge())
void lists(void) IN(3,x_lists())
void options(void) IN(3,x_options())
void x_howto(void); void howto(void) IN(3,x_howto())
void x_trophies(void); void trophies(void) IN(3,x_trophies())
void ending(void) IN(3,x_ending())
/* status bar cells: here because every bank writes them */
void hs_(u8 r,u8 x,u8 t){ if(hud[r][x]!=t){ hud[r][x]=t; DI; huddirty|=5<<r; EI; } }
void hudtext(u8 r,u8 x,const char*s){ while(*s) hs_(r,x++,176+rasc[*s++-32]); }
