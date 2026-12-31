/* Parametric course generator. A course is 11 dials plus a seed = 40 bits = a 10 letter code. */
#include "mr.h"
#define track_build x_build
#define course_encode x_encode
#define course_decode x_decode
#define course_pack x_pack
#define course_unpack x_unpack
#define course_preset x_preset
course crs;
static const u8 cbits[C_N]={1,3,3,3,3,3,3,3,2,3,3,8,2};
u8 twid[128],toktot; s8 tcurve[128]; u8 thill[128],titem[128],tscen[256]; u8 tlen,tlaps;
static const char alpha[33]="ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
void course_pack(u8*b){
	u8 i,k,n=0; for(i=0;i<5;i++) b[i]=0;
	for(i=0;i<C_N;i++) for(k=0;k<cbits[i];k++){ if(k<8&&(crs.v[i]>>k)&1) b[n>>3]|=1<<(n&7); n++; }
}
void course_unpack(const u8*b){
	u8 i,k,n=0,x;
	for(i=0;i<C_N;i++){ x=0; for(k=0;k<cbits[i];k++){ if(k<8&&(b[n>>3]>>(n&7))&1) x|=1<<k; n++; } crs.v[i]=x; }
}
static u8 csum(const u8*b){ u8 i,s=0x35; for(i=0;i<5;i++){ s=(s<<1)|(s>>7); s^=b[i]; s+=0x1b; } return s; }
void course_encode(u8*s){
	u8 b[7],i,k,n=0,x; course_pack(b);
	b[5]=csum(b); b[6]=(b[5]>>3)&3;
	x=b[5]; for(i=0;i<5;i++){ x=(x*5)+0x3d; b[i]^=x; }
	for(i=0;i<10;i++){ x=0; for(k=0;k<5;k++){ if((b[n>>3]>>(n&7))&1) x|=1<<k; n++; } s[i]=alpha[x]; }
	s[10]=0;
}
u8 course_decode(const u8*s){
	u8 b[7],i,k,n=0,x; for(i=0;i<7;i++) b[i]=0;
	for(i=0;i<10;i++){ for(x=0;x<32&&alpha[x]!=s[i];x++); if(x==32) return 0; for(k=0;k<5;k++){ if((x>>k)&1) b[n>>3]|=1<<(n&7); n++; } }
	x=b[5]; for(i=0;i<5;i++){ x=(x*5)+0x3d; b[i]^=x; }
	if(csum(b)!=b[5]||b[6]!=((b[5]>>3)&3)) return 0;
	course_unpack(b); return 1;
}
void course_preset(u8 list,u8 i){
	/* list 0 = world tour, each race designed by hand (see tools/stages.py); 1..3 = easy, medium, hard course lists */
	u8 lv,k;
	if(list==0){ stage_info(i); for(k=0;k<C_N;k++) crs.v[k]=stg.cv[k]; return; }
	lv=(list-1)*2+(i>>2)+(list==3); if(lv>7) lv=7;
	k=(i*11+list*7)&31; stage_info(k); for(i=0;i<C_N;i++) crs.v[i]=stg.cv[i];
	/* same places as the tour, reshaped for the level */
	crs.v[C_SHARP]=lv; crs.v[C_DIFF]=lv; crs.v[C_SEED]=k*29+list; crs.v[C_OBST]=lv>>1; crs.v[C_CURVES]=2+(lv>>1)+(k&1); crs.v[C_LEN]=1+(lv>>1)+(k&1); crs.v[C_TYPE]=(k%3==2);
}
void track_build(void){
	u8 i,j,n,c,b[5]; s8 g,d,last=0; u8 w=0,sp=stg.pad_; u16 h=0xace1;
	course_pack(b); for(i=0;i<5;i++) h=(h<<3)^(h>>5)^b[i]^((u16)b[i]<<7);
	srnd(h); for(i=0;i<8;i++) rnd();
	if(crs.v[C_TYPE]){ tlen=60+crs.v[C_LEN]*9; tlaps=1; } else { tlen=36+crs.v[C_LEN]*8; tlaps=3; }
	for(i=0;i<128;i++){ tcurve[i]=0; thill[i]=2<<4; titem[i]=0; twid[i]=0; }
	i=5;
	while(i<tlen-12){
		n=5+(rnd()&3);
		if((rnd()&7)<=crs.v[C_CURVES]){
			c=1+(u8)((rnd()&0xff)%(u8)(1+((crs.v[C_SHARP]*5+3)>>3)+(crs.v[C_SHARP]==7)));
			if(crs.v[C_SHARP]>3&&c<2) c=2; if(c>6) c=6;
			g=(rnd()&1)?c:-c; if(g==last) g=-g;
			last=g;
			for(j=0;j<n&&i<tlen-5;j++) tcurve[i++]=g;
			if((rnd()&7)>crs.v[C_CURVES]) i+=5;
		} else { i+=n; last=0; }
	}
	if(crs.v[C_HILLS]||(sp&3)){
		g=0; i=4+(rnd()&3);
		while(i<tlen-14){
			d=0;
			if(w){ thill[i]|=w==1?6:8; n=6; w=0; goto fill; }
			if((sp&3)&&i<tlen-28&&(rnd()&7)<3){          /* the road narrows or widens for a while */
				w=(sp&3)==3?1+(rnd()&1):sp&3; thill[i]|=w==1?5:7; n=8+(rnd()&3); goto fill;
			}
			if(crs.v[C_HILLS]&&(rnd()&7)<=crs.v[C_HILLS]){
				d=((rnd()&7)<crs.v[C_STEEP])?2:1; if(rnd()&1) d=-d;
				if(g+d>2||g+d<-2) d=-d;
				if(g>0&&(rnd()&1)) d=-g; else if(g<0&&(rnd()&1)) d=-g;
			}
			n=6+(u8)((rnd()&7)>crs.v[C_HILLS]?3:0);
			if(d){ thill[i]|=d==1?1:d==2?2:d==-1?3:4; g+=d; }
fill:		for(j=0;j<n;j++){ thill[i]=(thill[i]&15)|((g+2)<<4); twid[i]=w; i++; }
		}
		if(g){ thill[i]|=g==-1?1:g==-2?2:g==1?3:4; }
	}
	/* set pieces: tunnels, avenues of roadside objects, banners at the line and at each quarter */
	if(sp&4) for(n=0;n<1+(tlen>70);n++){ i=8+(u8)((rnd()&0xff)%(u8)(tlen-24)); twid[i]|=TW_POR; for(j=0;j<9;j++) twid[i++]|=TW_TUN; }
	if(sp&32) for(n=0;n<2;n++){ i=6+(u8)((rnd()&0xff)%(u8)(tlen-20)); for(j=0;j<8;j++) twid[i++]|=TW_AVE; }
	if(sp&64) for(i=1;i<tlen;i++) if((twid[i]&3)==2&&(twid[i-1]&3)==2&&(twid[i+1]&3)==2) twid[i]|=TW_DIV;
	twid[(tlen>>1)+2]|=TW_LMK;
	twid[0]|=TW_GAN; twid[1]|=TW_GAN; for(i=1;i<4;i++) twid[(u8)(((u16)tlen*i)>>2)]|=TW_GAN;
	/* pickups and hazards */
	n=13; toktot=0; w=0;
	for(i=6;i<tlen-2;i++){
		c=rnd()&7; if(c==7) c=3;
		if(--n==0){ titem[i]=1|((2+(rnd()&1)+(rnd()&1))<<3); n=26; }                 /* fuel */
		else if(n==8) titem[i]=2|(c<<3);               /* nitro */
		else if(n==20||n==14||n==4){ if(i<tlen-5){ toktot+=3; titem[i]=3|(c<<3); titem[++i]=3|(c<<3); titem[++i]=3|(c<<3); n-=2; } }
		else if(w){ titem[i]=4|(w<<3); if(++last==5) w=0; }       /* roadworks: one lane shut for five segments */
		else if((sp&16)&&(rnd()&15)==0&&i<tlen-9){ w=(rnd()&1)?6:7-6; last=0; }
		else if((rnd()&15)<crs.v[C_OBST]) titem[i]=((rnd()&1)?4:5)|(c<<3);
	}
	/* a split road: tokens on the calm side, boost pads among obstacles on the quick side */
	for(i=1;i<tlen;i++) if((twid[i]&TW_DIV)&&(u8)((titem[i]&7)-1)>1){ if((titem[i]&7)==3) toktot--; titem[i]=(i&1)?5|(5<<3):(i&2)?4|(6<<3):3|(1<<3); if((titem[i]&7)==3) toktot++; }
	for(i=0;;i++){
		j=0;
		if((rnd()&7)<=crs.v[C_SCENE]){
			if(crs.v[C_SCATTER]==0) j=0x80|((i&1)<<1)|((i>>4)&1);
			else { j=0x80|(rnd()&3); if(crs.v[C_SCATTER]>1) j|=(rnd()&(crs.v[C_SCATTER]==3?7:3))<<2; else if(!(i&4)) j&=~1; }
		}
		tscen[i]=j; if(i==255) break;
	}
	j=((tlen>>1)+2)<<1; tscen[j]=tscen[j-1]=tscen[j+1]=0;            /* clear ground round the landmark */
	if(mirror){        /* the same roads the other way round */
		for(i=0;i<128;i++){ tcurve[i]=-tcurve[i]; if(titem[i]) titem[i]=(titem[i]&7)|((6-((titem[i]>>3)&7))<<3); }
		for(i=0;;i++){ tscen[i]^=2; if(!(tscen[i]&0x80)) tscen[i]=0; if(i==255) break; }
	}
}
