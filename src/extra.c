/* race helpers in bank 3: status bar, autopilot, how the rivals think, two players bumping */
#include "mr.h"
#define CH(c) (176+rasc[(c)-32])
#define DG(n) (177+(n))
#define ICON(n) (176+RICONS+(n))
u8 edgeof(u8 s); extern u8 onc_slot;
extern u16 ppos[2],pspd16[2],pfuel[2],osp[],obase[],clockt,tsec,endt,ptop[2]; extern s16 px[2],gap,orel[],ocz[2];
extern s8 ox[],otx[],ocx[2]; extern u8 ord[],nopp,plap[2],pnit[2],ptok[2],pturbo[2],pdone[2],prank[2],gear[2],gfc,wait_,pseg[2],pair[2],pspin[2];
u8 hit_,grudge[5],bumpt;
static void h2(u8 r,u8 x,u8 v){ u8 t=0; while(v>=10){ v-=10;t++; } hs_(r,x,t?DG(t):176); hs_(r,x+1,DG(v)); }
static void h3(u8 r,u8 x,u16 v){ u8 t=0; while(v>=100){ v-=100;t++; } hs_(r,x,t?DG(t):176); { u8 w=(u8)v,q=0; while(w>=10){ w-=10;q++; } hs_(r,x+1,(q||t)?DG(q):176); hs_(r,x+2,DG(w)); } }
static void hbar(u8 r,u8 x,u8 n,u8 v,u8 sh){ /* v 0..255 */ u8 i,f=(u8)(v>>sh); for(i=0;i<n;i++){ hs_(r,x+i,f>=2?ICON(0):f?ICON(1):ICON(2)); f=f>2?f-2:0; } }
static void total(u8 r,u8 x){ hs_(r,x,CH('/')); if(nviews==1&&nopp>8){ hs_(r,x+1,DG(2)); hs_(r,x+2,DG(0)); } else hs_(r,x+1,DG(nopp+players)); }
void x_hud(u8 v){
	u8 r=v,i;
	if(nviews==1){
		switch(gfc&3){
		case 0: if(!trial){ h2(0,1,prank[0]); total(0,3); } h3(0,22,ptop[0]?pspd16[0]>>4:0); break;
		case 1: if(opt_man) hs_(0,30,DG(gear[0])); h3(0,22,pspd16[0]>>4); hs_(0,9,DG(plap[0]>=tlaps?tlaps:plap[0]+1)); break;
		case 2: hbar(1,2,8,pfuel[0]>>8,4); break;
		case 3: if(!endt) for(i=0;i<5;i++) hs_(1,12+i,i<pnit[0]?ICON(3):176); hs_(1,19,ICON(4)); h2(1,20,ptok[0]);
			if(rules) h3(1,27,clockt); 
			{ static u8 m,s; u16 t=tsec; m=0; while(t>=60){ t-=60;m++; } s=(u8)t; hs_(0,14,DG(m)); hs_(0,15,CH(':')); i=0; while(s>=10){ s-=10;i++; } hs_(0,16,DG(i)); hs_(0,17,DG(s)); }
		}
	} else if(pdone[v]||res[v].retired){
		/* this player is through: place, and how long the other one has left */
		for(i=3;i<32;i++) if(i==3||i==11||i==12||i==16||i==17||i==25||i>=28) hs_(r,i,176);
		if(endt||!wait_) for(i=18;i<28;i++) hs_(r,i,176);
		if(pdone[v]){ hudtext(r,4,"FINISH!"); hs_(r,13,DG(res[v].pos)); total(r,14); } else hudtext(r,4,rules?"TIME UP":"NO FUEL");
		if(!endt&&wait_&&wait_<100){ hudtext(r,18,v?"P1 TIME":"P2 TIME"); h2(r,26,wait_); }
	} else {
		switch((gfc>>1)&3){
		case 0: h2(r,3,prank[v]); total(r,5);
			/* distance to the other player in car lengths: + in front, - behind */
			{ s16 g=v?gap:-gap; u8 c=0; hs_(r,29,g<0?254:253); if(g<0) g=-g; g>>=6; if(g>99) g=99; while(g>=10){ g-=10;c++; } hs_(r,30,DG(c)); hs_(r,31,DG((u8)g)); } break;
		case 1: hs_(r,9,DG(plap[v]>=tlaps?tlaps:plap[v]+1)); hs_(r,18,ICON(3)); hs_(r,19,DG(pnit[v])); break;
		case 2: hbar(r,13,4,pfuel[v]>>8,5); hs_(r,21,ICON(4)); h2(r,22,ptok[v]); break;
		case 3: h3(r,25,pspd16[v]>>4); if(opt_man) hs_(r,24,DG(gear[v]));
		}
	}
}
u8 x_auto(u8 v){
	u8 k=16,s=(u8)(ppos[v]>>9)+1,i; s16 t=0; if(s>=tlen) s-=tlen;
	if((titem[s]&0x87)>0&&(titem[s]&0x87)<4) t=(s16)((titem[s]>>3)&7)*32-96;
	else { i=s+1>=tlen?0:s+1; if((titem[s]&7)<4&&(titem[i]&7)>=4) s=i; }
	if(!(titem[s]&0x80)&&(titem[s]&7)>=4) t=((titem[s]>>3)&7)>2?-64:64;
	for(i=0;i<3;i++){ u8 o=ord[i]; s16 z=orel[o]-(v?gap:0); if(z>120&&z<700&&osp[o]<spd[v]){ s16 dx=(s16)ox[o]*2-px[v]/16; if(dx<60&&dx>-60) t=dx>0?px[v]/16-70:px[v]/16+70; } }
	if(onc_slot&&!v) for(i=0;i<2;i++) if(ocz[i]>60&&ocz[i]<1500){ s16 dx=(s16)ocx[i]*2-px[0]/16; if(dx<64&&dx>-64) t=40; else if(t<0) t=20; }
	if((twid[s]&3)==1) t>>=1;
	if(t>100) t=-60; if(t<-100) t=60;
	t-=px[v]/16; if(t>10) k|=8; else if(t<-10) k|=4;
	if(pnit[v]&&!pturbo[v]&&(frames&0x7f)==0) k|=32;
	return k;
}
void x_minds(u8 n,u16 d0){
	static u8 ai; u8 i,j; s16 z;
	/* a few of them think on each pass. 0-4 are the named drivers: ROOK blocks, MIRA hardly lifts for bends,
	   DUKE is quickest on the straights, SABLE leans on you, OTTO fires bursts of nitro */
	if(nopp&&!trial) for(j=0;j<((nopp<3||nviews==2)?1:3);j++){
		s8 c=0; u8 w=0; s16 mx=px[0]>>5;
		if(++ai>=nopp) ai=0; i=ai; z=orel[i];
		if(z<7000&&z>-3000){ s16 g=(s16)pseg[0]+(z>>9); if(g>=tlen) g-=tlen; if(g<0) g+=tlen; c=tcurve[(u8)g]; w=twid[(u8)g]&3; if(c<0) c=-c; }
		{ u8 h=rnd()&(boss?255:63); if(h<6) otx[i]=(s8)(h*18)-45; }
		if(((boss&&(tsec&7)<3)||(!boss&&i==0)||(!boss&&i==3)||(i&7)==7||(!boss&&i<5&&grudge[i]))&&z>130&&z<620&&spd[0]>osp[i]) otx[i]=(s8)(mx>50?50:mx<-50?-50:mx);      /* close the door */
		if(!boss&&(i==3||(i<5&&grudge[i]>1))&&z>60&&z<130) otx[i]=(s8)(mx>50?50:mx<-50?-50:mx);
		if(w==1){ if(otx[i]>24) otx[i]=24; if(otx[i]<-24) otx[i]=-24; }
		if(gst){ u16 b=obase[i]; u8 lift=i==1?1:i==2?5:3; b-=mul8((u8)c,lift);
			if(i==4&&(tsec&15)<3) b+=45;
			if(i<5&&!boss) b+=mul8(grudge[i]>3?3:grudge[i],3);                 /* they remember being rammed */
			if(boss){ if(z>900) b-=22; else if(z<-500) b+=30; else if((tsec&31)<3) b+=36; }
			else if(z>3500) b-=26; else if(z<-1500) b+=12;
			if(osp[i]<b) osp[i]+=(b-osp[i]>40)?30:4; else if(osp[i]>b) osp[i]-=osp[i]-b>12?9:3; }
		if(ox[i]<otx[i]-2) ox[i]+=3; else if(ox[i]>otx[i]+2) ox[i]-=3;
	}
	/* oncoming traffic keeps to its own side */
	if(onc_slot&&gst==1) for(i=0;i<2;i++){
		if(ocz[i]<0){ if((rnd()&63)==0&&(twid[pseg[0]]&3)!=1){ ocz[i]=2500; ocx[i]=(rnd()&1)?-20:-46; } }
		else { ocz[i]-=(s16)d0+mul8(n,11); z=((s16)ocx[i]<<1)-(px[0]>>4);
			if(ocz[i]<130&&ocz[i]>50&&z<44&&z>-44&&!pair[0]&&!pspin[0]&&!pdone[0]&&!res[0].retired){ hit_=1; ocz[i]=-1; } }
	}
}
/* each island has its own trouble: things roll across at Copper Mesa, Pinefall and Frostgate, rocks fall at Ember Pass, wind at Stormhead */
void x_hazards(u8 n,u16 d){
	static s8 hv; s16 q; static const u8 kinds[8]={0,1,1,1,0,3,2,4};
	hzk=kinds[crs.v[C_THEME]]; if(tsec<4||trial||boss){ hz_z=0; return; }
	if(hzk==3){
		if(gust){ u8 g=gust&127,v; q=(gust&128)?-(s16)(n*12):(s16)(n*12); for(v=0;v<nviews;v++) if(!pair[v]&&!pdone[v]) px[v]+=q; g=g>n?g-n:0; gust=g?(gust&128)|g:0; }
		else if((rnd()&255)==0){ gust=(rnd()&128)|90; play_sfx(10); }
		return;
	}
	if(nviews==2||hzk==0||hzk==4||(hzk==1&&stg.obs)) return;
	if(hz_z>0){
		hz_z-=(s16)d;
		if(hzk==1) hz_x+=hv*(s8)n; else if(hz_h&&hz_z<1100){ hz_h-=(s16)n*3; if(hz_h<=0){ hz_h=0; play_sfx(12); shake=6; } }
		q=hz_x-(px[0]>>4);
		if(hz_z<135&&hz_z>55&&q<36&&q>-36&&hz_h<20&&!pair[0]&&!pspin[0]&&!pdone[0]){ hit_=1; hz_z=0; }
		if(hz_x>200||hz_x<-200) hz_z=0;
	} else if((rnd()&63)==0&&!(twid[pseg[0]]&TW_TUN)){
		hz_z=2300; if(hzk==1){ hz_h=0; if(rnd()&1){ hz_x=-190; hv=2; } else { hz_x=190; hv=-2; } } else { hz_h=127; hz_x=(s16)(rnd()&127)-64; }
	}
}
/* split screen: the two players' cars are solid to each other */
void x_bump(u8 n){
	s16 dx; u8 f,b;
	if(bumpt){ bumpt=bumpt>n?bumpt-n:0; return; }
	if(gap>58||gap<-58||pdone[0]||pdone[1]||pair[0]||pair[1]) return;
	dx=(px[1]-px[0])>>4; if(dx>52||dx<-52) return;
	bumpt=14; play_sfx(3);
	if(dx>=0){ px[0]-=260; px[1]+=260; } else { px[0]+=260; px[1]-=260; }
	f=gap>0?1:0; b=f^1;                       /* front, back */
	if(pspd16[b]>pspd16[f]){ u16 t=(pspd16[b]-pspd16[f])>>1; pspd16[b]-=t+(t>>1); pspd16[f]+=t; }
}
