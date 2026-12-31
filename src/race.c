#include "mr.h"
#define NOPP 19
result res[2]; u8 players=1,rules,demo,gst,carsel[2]={0,1}; u8 upg[5];
/* player state, one array per field */
u16 ppos[2],pspd16[2],pfuel[2],plast[2]; s16 px[2]; u8 plap[2],pnit[2],ptok[2],pturbo[2],pdone[2],prank[2],pskid[2],psteer[2];
u16 pstep,fdist[2]; u8 pprev[2]; u16 ptop[2]; u8 pacc[2],pgrip[2],pfr[2],pnlen[2];
s16 gap; s16 mtnacc[2]; u16 obase[NOPP]; extern u8 opt_auto; extern volatile u8 flash; void music_hold(u8 on); void ck_reset(u8 v);
s16 orel[NOPP]; s8 ox[NOPP],otx[NOPP]; u16 osp[NOPP]; u8 ord[NOPP]; u8 nopp;
static u16 tics; u16 fuelrate; u16 clockt; u8 slip; static u8 cd; u8 paused; u16 endt; u8 gfps; u8 gfc; static u8 gf0;
u16 tsec_,tsec; static u16 ptotal; s16 vis; u8 tsub; u8 flick; u8 hs[2]; static u8 light; u8 draft; s8 pst[2]; u8 pcan[2],pspin[2],pair[2],gear[2],pseg[2]; u8 tun; u8 ck_; static u16 f1; u8 drv[5]; u8 trial,ghost_ok; u16 ghost_n; u8 grec[240]; static u16 rt; static u8 gidx,gacc; static u16 gd8,p8l; s16 ocz[2]; s8 ocx[2]; extern u8 opt_man;
/* engine note at idle for each car: smaller is higher */
static const u16 ebase[10]={900,860,780,980,820,700,760,1000,740,660};
extern const u16 gtop_[6];
#define gtop gtop_
void draw_view(u8 v); void cam(u8 v);
#define CH(c) (176+rasc[(c)-32])
#define DG(n) (177+(n))
#define ICON(n) (176+RICONS+(n))
u8 edgeof(u8 s){ s=twid[s]&3; return s==1?84:s==2?158:134; }       /* kerb, in world units */
u8 opt_steer=1,opt_diff=1; u8 airt; u8 wait_,boss,duel,mirror,pcrash[2],opt_rule; static u8 wsub; u8 mercy[2]; extern u8 bumpt;
static void car_setup(u8 v){
	const u8*s=car_stat[carsel[v]]; u8 u0=upg[0],u1=upg[1],u2=upg[2],u3=upg[3],u4=upg[4];
	ptop[v]=(290+(u16)(s[0]+u0)*6)<<4;     /* 12.4 speed, 4 more fraction bits */
	pacc[v]=12+(s[1]+u1)*2; pgrip[v]=16-(s[2]+u2); pfr[v]=8-((s[3]+u3)>>1); pnlen[v]=90+(s[4]+u4)*12;
}
void crash(u8 v,u16 to){
	if(pspin[v]) return;
	pcrash[v]++;
	if(pspd16[v]>(230<<4)){ pspin[v]=opt_diff==0?30:44; if(!v||nviews==2) shake=16; play_sfx(11); }       /* fast: the car spins all the way round */
	else { if(pspd16[v]>to) pspd16[v]=to; play_sfx(3); }
}
#define trial_skip(k) 0
void stand(void);
static const u8 kerb[4]={134,84,158,134};
#define edgeof(s) kerb[twid[s]&3]
#define v 0
#define DRIVE drive0
#define OWN own_car0
#include "drive.h"
#undef v
#undef edgeof
void drive1(u8 n); void own_car1(void);
static u8 rk,rn; static u16 rd; static u8 near_[NOPP+1],nnear;
/* z += speed*n - d for every rival, counts those ahead, lists those close by */
static void move_all(void) __naked { __asm
	xor a
	ld (_rk),a
	ld (_nnear),a
	ld a,(_nopp)
	or a
	ret z
	ld b,a
	ld de,#_osp
	ld hl,#_orel
1$:	push bc
	push hl
	ex de,hl
	ld e,(hl)
	inc hl
	ld d,(hl)
	inc hl
	push hl            ; next speed
	ld a,(_rn)
	ld b,a
	ld h,d
	ld l,e
	dec b
	jr z,3$
2$:	add hl,de
	djnz 2$
3$:	xor a
	add hl,hl
	rla
	add hl,hl
	rla
	add hl,hl
	rla
	add hl,hl
	rla
	ld l,h
	ld h,a             ; speed*n / 16
	ld de,(_rd)
	or a
	sbc hl,de
	ex de,hl           ; de = change in distance
	pop bc             ; bc = next speed
	pop hl
	ld a,(hl)
	add a,e
	ld (hl),a
	ld e,a
	inc hl
	ld a,(hl)
	adc a,d
	cp a,#0x6c
	jr c,4$
	cp a,#0x94
	jr nc,4$
	bit 7,a
	ld a,#0x6b
	jr z,4$
	ld a,#0x95
4$:	ld (hl),a
	inc hl
	ld d,b
	ld b,e             ; low byte of the distance
	ld e,c
	or a
	jp m,5$
	jr nz,6$
	; within 256 units: remember its number
	ex (sp),hl
	push hl            ; h = countdown
	ld a,(_nopp)
	sub a,h
	push de
	ld hl,#_nnear
	ld e,(hl)
	inc (hl)
	ld d,#0
	ld hl,#_near_
	add hl,de
	ld (hl),a
	pop de
	pop hl
	ex (sp),hl
	ld a,b
	cp a,#101
	jr c,5$
6$:	ld a,(_rk)
	inc a
	ld (_rk),a
5$:	pop bc
	dec b
	jp nz,1$
	ret
__endasm; }
/* one bubble pass from far to near keeps the nearly sorted order list sorted */
static void sort1(void) __naked { __asm
	ld a,(_nopp)
	cp a,#2
	ret c
	dec a
	ld b,a
	ld e,a
	ld d,#0
	ld hl,#_ord
	add hl,de          ; last
	ld a,(hl)
	ex de,hl           ; de = &ord[i]
	call key
1$:	; bc.b loop, de=&ord[i], hl=key(ord[i])
	push hl
	dec de
	ld a,(de)
	call key           ; hl = key of the nearer one
	pop iy             ; iy = farther key
	push bc
	push hl
	ld b,h
	ld c,l
	push iy
	pop hl
	or a
	sbc hl,bc          ; far - near
	pop hl
	pop bc
	jp pe,2$
	jp p,3$
	jr 4$
2$:	jp m,3$
4$:	; out of order: swap, carry the smaller key down
	ex de,hl
	ld a,(hl)
	inc hl
	ld c,(hl)
	ld (hl),a
	dec hl
	ld (hl),c
	ex de,hl
	push iy
	pop hl
3$:	djnz 1$
	ret
key:	ld l,a
	ld h,#0
	add hl,hl
	push de
	ld de,#_orel
	add hl,de
	pop de
	ld a,(hl)
	inc hl
	ld h,(hl)
	ld l,a
	ret
__endasm; }
static void touch(u8 i,u8 j,s16 q){
	s16 dx;
	if(pdone[j]||res[j].retired) return;                      /* parked: the others drive by */
	if(!j&&q>150){ dx=((s16)ox[i]<<1)-(px[0]>>4); if(dx<32&&dx>-32) draft=12; return; }      /* slipstream */
	if(q>20&&q<150){
		dx=((s16)ox[i]<<1)-(px[j]>>4);
		if(dx<50&&dx>-50){
			if(q>84){ if(spd[j]>osp[i]+140){ if(pturbo[j]&&i<5&&!boss){ osp[i]>>=1; orel[i]=j?gap+170:170; pspd16[j]-=pspd16[j]>>2; grudge[i]++; play_sfx(11); } else { crash(j,60<<4); osp[i]+=40; } } else if(spd[j]>osp[i]){ if(i<5&&!boss&&spd[j]>osp[i]+50&&grudge[i]<200) grudge[i]++; pspd16[j]=osp[i]>40?(osp[i]-40)<<4:0; osp[i]+=30; orel[i]=j?gap+158:158; play_sfx(3); } }
			else if(osp[i]>spd[j]){ osp[i]=spd[j]>10?spd[j]-10:0; otx[i]=dx>0?52:-52; }
		}
	}
}
/* finishing order of the five named drivers for the championship */
void stand(void){ u8 i,j,r; if(nopp<5) return; for(i=0;i<5;i++){ r=1; for(j=0;j<nopp;j++) if(orel[j]>orel[i]) r++; if(orel[i]<100) r++; if(nviews==2&&orel[i]<100+gap) r++; drv[i]=r; } }
static void rivals(u8 n,u16 d0){
	u8 i,j; s16 z; const s16*zp;
	if(!gst) n=0;
	rn=n; rd=d0; if(draft) draft--;
	if(trial){ prank[0]=1; return; }
	if(n){ move_all(); if(!pdone[0]) prank[0]=rk+1+(nviews==2&&gap>0);
		for(j=0;j<nnear;j++) touch(near_[j],0,orel[near_[j]]); }
	hit_=0; minds(n,d0); hazards(n,d0);
	if(hit_){ if(pspd16[0]<3760) pspd16[0]=3760; crash(0,0); }
	if(nviews==2&&n){ u8 r=gap<=0; zp=orel; for(i=0;i<nopp;i++){ z=*zp++-gap; if(z>100){ r++; if(z<150) touch(i,1,z); } else if(z>20) touch(i,1,z); } if(!pdone[1]) prank[1]=r+1; }
	sort1();
}
/* time trial: write down where we are every 80 ticks, and move the ghost along its own notes */
static void ghosting(u8 n){
	u16 p8=mul8(plap[0],tlen)*64+(ppos[0]>>3); u8 i;
	gacc+=n; rt+=n;
	if(gacc>=80){ gacc-=80;
		if(ghost_ok&&gidx<120) gd8+=(u16)ghost[gidx<<1]<<1;
		if(gidx<120){ grec[gidx<<1]=(u8)((p8-p8l)>>1); p8l=p8-((p8-p8l)&1); grec[(gidx<<1)|1]=(u8)(px[0]>>5); gidx++; } }
	if(ghost_ok){ s16 q; u16 g=gd8; i=gidx<120?ghost[gidx<<1]:0; g+=(u16)(mul8(i,gacc)/40);
		q=(s16)(g-p8); if(q>3000) q=3000; if(q<-3000) q=-3000; orel[0]=100+q*8; if(gidx<120) ox[0]=(s8)ghost[(gidx<<1)|1]; }
}
void race_main(void){
	u8 i,n; u16 d;
	stage_info(STAGE()); track_build();
	nviews=players; slip=stg.surf==3?4:stg.surf?2:0; vis=stg.wx==4?1100:2560; light=0; draft=0; pst[0]=pst[1]=0; ptotal=(u16)tlaps*tlen;
	nopp=nviews==1?NOPP:7; if(trial) nopp=ghost_ok?1:0; if(boss) nopp=1; if(duel) nopp=0;
	for(i=0;i<2;i++){
		car_setup(i); ppos[i]=0; pspd16[i]=0; pfuel[i]=0xffff; plast[i]=0; px[i]=nviews==1?640:(i?900:-900); plap[i]=pturbo[i]=pdone[i]=ptok[i]=pskid[i]=0; pnit[i]=3; psteer[i]=1; prank[i]=nopp+players; pprev[i]=255; mtnacc[i]=0; mtn[i]=0; pspin[i]=pair[i]=pseg[i]=0; pcan[i]=255; pcrash[i]=0; fdist[i]=0; mercy[i]=0; gear[i]=1; ocz[i]=-1;
		res[i].pos=0; res[i].retired=0; res[i].tokens=0; res[i].points=0; res[i].time=0;
	}
	gap=0; tsec=0; tsub=0; gst=0; cd=0; paused=0; endt=0; gfc=0; tics=0; nmi_flag=0; gfps=0;
	wait_=0; wsub=0; tun=0; rt=0; gidx=0; gacc=0; gd8=0; p8l=0; fuelrate=(u16)((opt_diff==0?24000ul:32000ul)/((u16)tlaps*tlen)); hz_z=0; gust=0; airt=crs.v[C_THEME]==7?60:30;
	clockt=((u16)tlaps*tlen*(u8)(36-crs.v[C_DIFF]))/50+6; ck_=(u8)((clockt*3/4)/((u8)(tlaps<<2)))+1; clockt=clockt/3+4;
	for(i=0;i<nopp;i++){ orel[i]=260+(nopp-1-i)*(nviews==1?92:110); ord[nopp-1-i]=i; ox[i]=(i&1)?32:-32; otx[i]=ox[i]; osp[i]=0; obase[i]=(crs.v[C_TYPE]?190:202)+crs.v[C_DIFF]*6+(nviews==1?(NOPP-1-i)+(NOPP-1-i)/2:(6-i)*4)+(i==2?10:0); if(opt_diff==0) obase[i]-=16; else if(opt_diff==2) obase[i]+=12; }
	if(boss){ orel[0]=420; obase[0]=265+mul8(boss,6)+(mirror?8:0)-(opt_diff==0?16:0)+(opt_diff==2?10:0); }
	bumpt=0; view_reset();
	if(trial){ ox[0]=0; orel[0]=100; }
	for(i=0;i<5;i++) drv[i]=20;
	race_video(STAGE(),carsel[0],carsel[1]);
	if(nviews==1){ hudtext(0,8,"L"); hudtext(0,10,"/"); hs_(0,11,DG(tlaps)); hudtext(0,25,"KMH"); hudtext(1,1,"F"); if(rules) hudtext(1,25,"T"); }
	else for(i=0;i<2;i++){ hudtext(i,1,i?"P2":"P1"); hudtext(i,8,"L"); hudtext(i,10,"/"); hs_(i,11,DG(tlaps)); }
	for(n=0;n<nviews;n++) ck_reset(n);
	race_video_on();
	{ 
	  /* four different songs on every island; number 24 is for duels */
	  static const u8 which[32]={0,8,22,9,5,10,15,11,4,12,19,13,3,14,0,15,2,16,13,17,1,18,10,19,7,20,4,21,6,22,2,23};
	  if(!demo) play_song(boss?SONG_RACE25:SONG_RACE1+which[STAGE()]); }
	eng_vol=15; eng_on=opt_eng&&!demo; f1=tk; gf0=frames; tics=0;
	for(;;){
		{ u16 q; do{ DI; q=tk; EI; }while(q==f1); q-=f1; f1+=q; n=q>7?7:(u8)q; }
		gfc++; flick++;
		if((u8)(frames-gf0)>=60){ gfps=tics; tics=0; gf0+=60; } tics++;
		if(nmi_flag){ nmi_flag=0; paused^=1; if(paused){ spd[0]=spd[1]=0; hudtext(0,12," PAUSED "); music_hold(1); eng_on=0; } else { hudtext(0,12,"        "); music_hold(0); eng_on=opt_eng&&!demo; } }
		if(paused){ if((pad(0)&48)==48){ music_hold(0); res[0].pos=res[1].pos=0; res[0].retired=2; break; } DI; f1=tk; EI; 
			/* keep the picture as it was */ goto draw; }
		if(demo==1&&(pad(0)&48)) break;
		if(gst==0){
			endt+=n;
			i=(u8)(endt/50);
			if(i!=cd){ cd=i; if(i<4){ hs_(nviews==1?1:0,15,DG(4-i)); if(nviews==2) hs_(1,15,DG(4-i)); play_sfx(6); }
				else { gst=1; endt=0; play_sfx(7); hudtext(nviews==1?1:0,14,"GO!"); if(nviews==2) hudtext(1,14,"GO!"); for(i=0;i<nopp;i++) osp[i]=60+(i&7)*6; } }
			acc[0]=acc[1]=0; plast[0]=plast[1]=0;
		} else {
			tsub+=n; if(tsub>=60){ tsub-=60; if(!pdone[0]||(nviews==2&&!pdone[1])) tsec++; tsec_=tsec; 
				if(tsec==2){ if(nviews==1) hudtext(1,14,"   "); else hudtext(0,17," "),hudtext(1,17," "); }
				if(rules&&!pdone[0]&&clockt){ clockt--; if(clockt<10&&clockt) play_sfx(6); } }
			if(stg.wx==1&&!tun&&(rnd()&127)==0) flash=4;
			/* the light moves on with the race */
			if((gfc&31)==0){ u16 q=mul8(plap[0],tlen)+(u8)(ppos[0]>>9),w=(ptotal>>2)+1; for(i=0;i<3&&q>=w;i++) q-=w; if(i!=light&&!flash&&!tun){ light=i; set_light(i); } }
			i=twid[pseg[0]]&TW_TUN; if(i!=tun&&!flash){ tun=i; if(i) tunnel_light(); else set_light(light); ceiling(i); }
			if(trial) ghosting(n);
		}
		drive0(n); d=pstep;
		if(nviews==2){ drive1(n); bump(n); }
		rivals(n,d);
		/* engine note: rises through each gear, and skids */
		if(gst||1){ u8 e=nviews==2&&(pdone[0]||res[0].retired); static const u8 rev[6]={0,37,56,56,56,28}; u8 g=gear[e]; u16 s=spd[e],lo=gtop[g-1]; s=s>lo?s-lo:0; eng_per=ebase[carsel[e]]-(mul8((u8)s,rev[g])>>3)+((5-g)<<3); eng_vol=(pdone[e]||res[e].retired)?(pspd16[e]?11:15):(s?6:8);
			if(!sfx_busy()&&(pskid[0]||pskid[1])) play_sfx(10); }
		if(gst){
			/* out of fuel, out of time, finished */
			for(i=0;i<nviews;i++) if(!pdone[i]){
				if((rules&&!clockt)||(!pfuel[i]&&pspd16[i]<=(71<<4))){ if(!res[i].retired){ res[i].retired=1; } }
			}
			i=(pdone[0]||res[0].retired)&&(nviews==1||pdone[1]||res[1].retired);
			if(i){ if(!endt){ if(nviews==1) hudtext(1,12,pdone[0]?"FINISH! ":(rules?"TIME UP ":"NO FUEL ")),hudtext(1,19,"    "); } endt+=n; if(endt>200) break; }
			else endt=0;
			/* split screen: once one player is through, the other has a limited time to get home */
			if(nviews==2&&!i&&(pdone[0]||pdone[1]||res[0].retired||res[1].retired)){
				if(!wait_&&!wsub){ wait_=opt_rule==1?200:opt_rule==2?3:45; wsub=60; }
				else if(opt_rule==1) ;
				else if(wsub>n) wsub-=n; else { wsub=60; if(wait_) wait_--; if(wait_&&wait_<10) play_sfx(6); if(!wait_){ i=(pdone[0]||res[0].retired)?1:0; res[i].retired=3; } }
			}
			if(demo==1&&tsec>28) break;
		}
draw:
		sprites_begin();
		for(i=0;i<nviews;i++) cam(i);
		own_car0(); if(nviews==2) own_car1();
		for(i=0;i<nviews;i++){ u8 w=(flick&1)?nviews-1-i:i; draw_view(w); draw_extra(w); }
		nflash=pturbo[0]||(nviews==2&&pturbo[1]);
		if(stg.wx&&!tun) for(i=0;i<6;i++){ u16 q=rnd(); pz_x=(q&0xf8); pz_y=(u8)(q>>8)>>1; pz_y+=48; put(188,0x11); }
		((u8*)((u16)satpg<<8))[sn]=0xd0;
		if(nviews==1){ s8 c=tcurve[(u8)(ppos[0]>>9)]; ryaw=c<-1?0:c>1?2:1; rival_yaw(); }
		if(!paused){ if(nviews==1) hud_draw(0); else { hud_draw(gfc&1); } }
		publish();
	}
	eng_on=0;
	race_video_off();
	for(i=0;i<nviews;i++) if(!pdone[i]&&!res[i].retired) res[i].retired=1;
}
