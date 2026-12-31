/* camera and scene drawing: kept in the fixed bank and compiled for speed */
#include "mr.h"
extern u16 ppos[2]; extern s16 px[2],orel[],gap,vis,ocz[2]; extern s8 ox[],ocx[2]; extern u8 ord[],nopp,flick,hs[2];
static u8 cseg[2],ckn[2],cdl[2],hkn[2],hbase[2];
static u8 rslot,bseg[2],bnext[2];
void view_reset(void){ cseg[0]=cseg[1]=bseg[0]=bseg[1]=255; }
static const u16 hillz[11]={2160,1700,1300,1000,756,548,388,271,191,140,0};
static const u8 pbase[9]={0,1,16,31,46,P_TAPER,P_TAPER+11,P_TAPER+22,P_TAPER+33};
static const u8 sc_t[3]={0,2,10},sc_c[3]={0x11,0x22,0x33};
static u8 s,c; static u16 z,off,p; static s16 q; static const u8*cl;
#define nviews 1
#define DV dv_full
#include "drawview.h"
#undef nviews
#undef DV
#define nviews 2
#define DV dv_split
#include "drawview.h"
#undef nviews
void draw_view(u8 v){ if(nviews==1) dv_full(0); else dv_split(v); }
void cam(u8 v){
	u8 s=(u8)(ppos[v]>>9),k,t; static u8 pose,dl,z0; static s8 c; s8 e; static u16 off,z; s16 l;
	c=tcurve[s]; off=ppos[v]&511; dl=0; z0=0;
	k=thill[s]&15; pose=(twid[s]&3)==1?P_NARROW:(twid[s]&3)==2?P_WIDE:0;
	if(k&&k<5) pose=pbase[k]+11+(u8)(off>>7);
	/* what lies ahead only changes when the camera enters a new piece of track */
	if(cseg[v]!=s){ cseg[v]=s; t=s; ckn[v]=0; hkn[v]=0;
		for(k=1;k<6;k++){ if(++t==tlen) t=0;
			if(!ckn[v]&&(e=tcurve[t]-c)!=0){ ckn[v]=k; cdl[v]=e<0?0x80|(u8)-e:e; }
			if(!hkn[v]&&(e=thill[t]&15)!=0){ hkn[v]=k; hbase[v]=pbase[e]; } } }
	if((k=ckn[v])!=0){ z=((u16)k<<9)-off; if(z<2480){ z0=(u8)(mul8((u8)(z>>4),52)>>8); dl=cdl[v]; } }
	if((k=hkn[v])!=0&&(!pose||(pose>=P_NARROW&&pose<=P_WIDE))){ z=((u16)k<<9)-off; if(z<2700){ const u16*h=hillz; t=0; while(z<*h){ h++; t++; } pose=hbase[v]+t; } }
	want_pose(v,pose);
	l=px[v]>>4; l=nviews==1?-((l>>2)+(l>>4)+(l>>6)):-(l>>2);
	if(l<-63) l=-63; if(l>63) l=63;
	build_view(v,c<0?0x80|(u8)-c:c,dl,z0,(u8)(64+l));
	hs[v]=(u8)(128-l);
}
