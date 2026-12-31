/* the scene for one player; compiled once for the full screen and once for the split screen */
static void DV(u8 v){
	u8 i,k; 
	static const u8 cl1[3]={18,43,62},cl2[3]={26,58,82},sl1[2]={21,56},sl2[2]={34,72};
	p=ppos[v]; pj_v=v?128:0; pj_r=region[v]; cl=nviews==1?cl1:cl2;
	/* rivals, nearest first */
	c=nviews==1?7:4; i=0;
	if(nviews==2){ q=v?100-gap:100+gap; pj_x=(s8)(px[v^1]>>5); if(q>104&&q<2560){ i=255; rslot=2; goto car; } }
	for(;i<nopp;i++){
		k=ord[i]; q=orel[k]; if(v) q-=gap;
		if(q<92) continue; if(q>=vis) break;
		pj_x=ox[k]; rslot=(nviews==1&&!lmk)?(k&3):(k&1); if(rslot==3&&onc_slot) rslot=1;
car:	if(project(q)){ k=pz_i; k=k<cl[0]?0:k<cl[1]?1:k<cl[2]?2:3; put(slot_t[rslot][k],slot_c[rslot][k]); }
		if(q>1200&&(nviews==2)) c=1; 
		if(!--c) break;
	}
	if(onc_slot) for(i=0;i<2;i++) if(ocz[i]>90){ pj_x=ocx[i]; rslot=3; if(project(ocz[i])){ k=pz_i; k=k<cl[0]?0:k<cl[1]?1:k<cl[2]?2:3; put(slot_t[3][k],slot_c[3][k]); } }
	/* pickups */
	s=(u8)(p>>9); off=(u16)p&511;
	z=280-off; if((s16)z<=0){ z+=512; if(++s==tlen) s=0; }
	for(i=nviews==1?4:3;i;i--){
		k=titem[s];
		if(k&&!(k&0x80)){ pj_x=(s8)(((k>>3)&7)<<4)-48; if((twid[s]&3)==1) pj_x/=2; if(project(z)){ 
			k&=7;
			if(k==4){ if(pz_i<40) put(122,0x11); else put(124,0x12); }
			else if(k==5){ if(pz_i>18) put(118,0x12); }
			else if(pz_i<32) put(k==1?186:k==2?190:104,0x11); else put(102+(k<<2),0x12); } }
		z+=512; if(++s==tlen) s=0;
	}
	/* banner: posts and a line of checkered panels over the road */
	{ u8 t=nviews==1?182:16; s=(u8)(p>>9); if(bseg[v]!=s){ bseg[v]=s; for(i=1;i<6;i++){ if(++s==tlen) s=0; if(twid[s]&(TW_GAN|TW_POR)) break; } bnext[v]=i<6?i:0; } i=bnext[v]; if(i){ s=(u8)(p>>9)+i; if(s>=tlen) s-=tlen; z=((u16)i<<9)-off; }
	if(i&&z<2500&&z>110){ s8 e=(twid[s]&3)==1?44:(twid[s]&3)==2?84:70; u8 h,g; s16 x0,x1;
		pj_x=-e; if(project(z)){
			u8 foot=pz_y; x0=pz_x; h=(pz_i>>1)+(pz_i>>3)+4;
			for(k=0;k<h;k+=8){ put(t,0x11); pz_y-=8; } k=pz_y; pz_y=foot; pj_x=e; project(z); x1=pz_x;
			for(k=0;k<h;k+=8){ put(t,0x11); pz_y-=8; }
			x1-=x0;
			if(x1<56){ pz_x=x0; for(k=0;k<=(u8)x1;k+=8){ put(t,0x11); pz_x+=8; } }
			else { g=(u8)((u16)x1>>3); pz_x=x0; for(k=0;k<7;k++){ pz_x+=g; put(t,0x11); } } } } }
	/* scenery */
	s=(u8)(p>>8); z=256-(p&255); c=tlen<<1; cl=nviews==1?sl1:sl2;
	for(i=(vis<2000||nviews==2)?4:9;i;i--){
		if(++s==c) s=0;
		k=tscen[s]; { u8 q=twid[s>>1]; if(q&TW_TUN){ k=0; if(s&1){ pj_x=(q&3)==1?46:72; if(project(z)){ pz_y-=pz_i>>1; put(nviews==1?182:16,0x11); } pj_x=-pj_x; if(project(z)){ pz_y-=pz_i>>1; put(nviews==1?182:16,0x11); } } }
			else if(q&TW_AVE) k=0x80|((s&1)<<1)|(q>>1&0); }
		if(k){ off=(k&1)?76:48; pj_x=88+(k&0x1c); if(!(k&2)) pj_x=-pj_x;
			if(project(z)){ k=pz_i; k=k<cl[0]?0:(k<cl[1]||nviews==2)?1:2; put((k?(u8)off:48)+sc_t[k],sc_c[k]); } }
		z+=256;
	}
}
