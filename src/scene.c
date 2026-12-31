/* extra things in the road scene: kerb posts, the divider of a split road, landmarks, moving hazards, debris */
#include "mr.h"
extern u16 ppos[2],pspd16[2]; extern u8 flick,pspin[2],hs[2],gfc; extern volatile u16 spd[2];
u8 hzk,lmk,gust; s16 hz_z,hz_x,hz_h;
void draw_extra(u8 v){
	u8 t=nviews==1?182:16,s=(u8)(ppos[v]>>8),k,q; u16 z=256-(ppos[v]&255); const u8 c=tlen<<1;
	/* a split road: posts down the middle */
	for(k=0;k<3;k++,z+=256){
		if(++s==c) s=0; q=twid[s>>1];
		if(q&TW_DIV){ pj_x=0; if(project(z)){ put(t,0x11); pz_y-=8; if(pz_i>30) put(t,0x11); } }
	}
	if(nviews==2) return;
	/* posts whip past at the kerb when you are quick */
	if(spd[0]>215){ z=136-(ppos[0]&255); if((s16)z<92) z+=256; if(z<330){ s=(u8)((ppos[0]+z)>>9); if(s>=tlen) s-=tlen; q=twid[s]; if(!(q&(TW_TUN|TW_GAN))){ q=(q&3)==1?46:(q&3)==2?86:73; pj_x=q; if(project(z)) put(t,0x11); pj_x=-(s8)q; if(project(z)) put(t,0x11); } } }
	/* landmark, once a lap */
	if(lmk){ s=(u8)(ppos[0]>>9); z=512-(ppos[0]&511); for(k=0;k<5;k++,z+=512){ if(++s==tlen) s=0; if(twid[s]&TW_LMK){ pj_x=mirror?-112:112; if(project(z)){ if(pz_i<34) put(176,0x12); else put(146,0x35); } break; } } }
	/* something rolling across, or falling */
	if(hz_z>90){ pj_x=(s8)(hz_x>>1); if(project(hz_z)){ if(hz_h) pz_y-=(u8)(mul8((u8)hz_h,pz_i)>>7); if(pz_i<20) put(122,0x11); else put(124,0x12); } }
	if(gust) for(k=0;k<4;k++){ q=(u8)(k*53+gfc*(gust&128?-19:19)); pz_x=q; pz_y=90+k*22; put(188,0x11); }
}
/* bits thrown off in a crash */
void draw_debris(u8 v,u8 x,u8 y){
	u8 a=44-(pspin[v]>44?44:pspin[v]),h; const u8 t=nviews==1?182:16; if(a>28) return;
	h=(u8)(mul8(a,28-a)>>3);
	spr((s16)x-a-a,(s16)y-h,t,0x11); spr((s16)x+a+a,(s16)y-h,188,0x11); spr((s16)x+a,(s16)y-h-h/2,t,0x11);
}
