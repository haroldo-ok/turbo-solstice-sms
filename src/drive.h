/* car physics and own-car drawing. Compiled once per player with v fixed, so every field is a plain address */
void DRIVE(u8 n){
	static s16 edge; u8 k,seg,it,th; static u16 d,s16v; u16 a; static s16 x; s16 t; s8 c;
	u8 over=pdone[v]||res[v].retired;
	x=px[v];
	if(over){ k=(gst&&x<(80<<4))?8:0; pturbo[v]=0; }      /* race done: ease off, pull over to the right and stop */
	else { k=demo?autopilot(v):pad(v); if(opt_auto&&!(k&2)) k|=16; }
	if(pspin[v]){ k=0; pspin[v]=pspin[v]>n?pspin[v]-n:0; }
	if(pair[v]){ pair[v]=pair[v]>n?pair[v]-n:0; if(!pair[v]) play_sfx(12); k&=~12; }
	d=acc[v]-plast[v]; a=d>>4; plast[v]+=a<<4;
	/* distance */
	if(!v) pstep=a;
	if(gst==1||pdone[v]){
		ppos[v]+=a;
		if(ppos[v]>=((u16)tlen<<9)){ u8 i; ppos[v]-=(u16)tlen<<9;
			if(!pdone[v]){ plap[v]++; for(i=0;i<tlen;i++) if((titem[i]&7)<3) titem[i]&=0x7f;
				pcan[v]=255; if(plap[v]>=tlaps){ pdone[v]=1; res[v].pos=prank[v]; res[v].time=tsec*10+tsub/6; res[v].tokens=ptok[v]; if(!v||!pdone[0]) stand(); res[v].fuel=pfuel[v]>>8; play_sfx(5); }
				else play_sfx(4); }
			}
	}
	if(v){                               /* player 2's lead, in 16 bits: quarter units */
		s8 l=plap[1]-plap[0]; s16 q=(s16)((ppos[1]>>2)-(ppos[0]>>2));
		if(l>1) q=7500; else if(l<-1) q=-7500; else if(l>0) q+=(s16)tlen<<7; else if(l<0) q-=(s16)tlen<<7;
		gap=q>7500?30000:q<-7500?-30000:q<<2;
	}
	seg=(u8)(ppos[v]>>9); c=tcurve[seg]; th=thill[seg]>>4; edge=(s16)edgeof(seg)<<4;
	if(seg!=pseg[v]){ pseg[v]=seg; a=thill[seg]&15;
		if((a==4&&pspd16[v]>(225<<4))||(a==3&&pspd16[v]>(320<<4))) pair[v]=airt;            /* over the crest and into the air */
		if((twid[seg]&TW_GAN)&&seg!=1&&rules&&gst==1&&!pdone[v]&&!v){ clockt+=ck_; play_sfx(4); } }
	/* engine */
	s16v=pspd16[v];
	if(gst==0){ s16v=0; }
	else {
		u16 top=ptop[v]; u8 ac=pacc[v];
		if(!v&&draft){ top+=20<<4; ac+=6; }
		if(pturbo[v]){ top+=80<<4; ac+=50; pturbo[v]=pturbo[v]>n?pturbo[v]-n:0; }
		top+=((u16)(2-th)<<7)+((u16)(2-th)<<6);    /* grade -2..2 : +-24 km/h */
		if(pspin[v]){ s16v=s16v>(u16)n*56+1600?s16v-(u16)n*56:1600; }
		if((x>edge||x<-edge)&&!pair[v]){ top=110<<4; if(s16v>top+(20<<4)) s16v-=(u16)n*60; }
		if(!pfuel[v]){ top=70<<4; }
		if(opt_man&&!demo){
			u8 g=gear[v]; if((k&1)&&!(pprev[v]&1)&&g<5) g++; if((k&2)&&!(pprev[v]&2)&&g>1) g--; gear[v]=g;
			if(!pturbo[v]&&top>(gtop[g]<<4)) top=gtop[g]<<4; if(g>1&&(s16v>>4)<gtop[g-2]) ac=2; else ac+=3;
		} else { u8 g=1; while(g<5&&(s16v>>4)>=gtop[g]) g++; gear[v]=g; }
		if(over){ a=(u16)n*42; s16v=s16v>a?s16v-a:0; }
		else if((k&16)&&s16v<top){ if(s16v>(200<<4)) ac=(ac>>1)+3; if(s16v>(270<<4)) ac=(ac>>1)+2; s16v+=mul8(ac,n); if(s16v>top) s16v=top; }
		else { a=(k&2)?(u16)n*75:(u16)n*18; if(s16v>top&&!(k&2)&&(k&16)) a=(u16)n*14; s16v=s16v>a?s16v-a:0; }
		if((k&32)&&!(pprev[v]&32)&&pnit[v]&&!pturbo[v]){ pnit[v]--; pturbo[v]=pnlen[v]; play_sfx(2); }
	}
	pprev[v]=k;
	pspd16[v]=s16v; spd[v]=s16v>>4;
	/* steering */
	{ u8 q=(u8)(spd[v]>>3),st=q>14?14:q; s16 pull; 
	psteer[v]=1;
	if(pair[v]||over) c=0;
	if(k&4){ x-=(s16)mul8(st*(u8)((slip?2:3)+opt_steer),n); psteer[v]=0; } else if(k&8){ x+=(s16)mul8(st*(u8)((slip?2:3)+opt_steer),n); psteer[v]=2; }
	if(c&&gst){ u8 m=c<0?-c:c; pull=(s16)mul8((u8)(mul8(m*(q>>1),pgrip[v]+slip)>>5),n); if(c>0) x-=pull; else x+=pull;
		mtnacc[v]+=(c>0?-(s16)(m*n):(s16)(m*n))*(q>>3); mtn[v]=(u8)(mtnacc[v]>>6);
		pskid[v]=(m>=4&&q>28&&(k&12)); } else pskid[v]=0;
	}
	if(twid[seg]&TW_TUN){ if(x>edge){ x=edge; if(s16v>(150<<4)) pspd16[v]-=60; } if(x<-edge){ x=-edge; if(s16v>(150<<4)) pspd16[v]-=60; } }     /* tunnel walls */
	if(x>3000) x=3000; if(x<-3000) x=-3000; px[v]=x;
	/* fuel */
	fdist[v]+=d>>6; if(gst==1&&!pdone[v]&&!rules&&((gfc^v)&3)==0){ a=fdist[v]*fuelrate>>5; fdist[v]=0; a=(a*pfr[v])>>3; if(pturbo[v]) a+=a>>2; pfuel[v]=pfuel[v]>a?pfuel[v]-a:0; }
	if(gst==1&&!over&&!rules&&pfuel[v]<11000u&&mercy[v]!=plap[v]+1){
		mercy[v]=plap[v]+1; for(th=0,it=seg;th<4;th++) if(++it>=tlen) it=0;
		titem[it]=1|(3<<3); }
	/* pickups: the car is 100 units ahead of the camera */
	if(gst==1&&!over){
		d=ppos[v]+100; it=(u8)(d>>9); if(it>=tlen) it=0;
		if(((u16)d&511)>=232&&((u16)d&511)<330){
			k=titem[it];
			if(k&&!(k&0x80)&&!pair[v]&&!trial_skip(k)){
				t=(s16)((k>>3)&7)*32-96; if((twid[it]&3)==1) t>>=1; t-=x>>4;
				if((k&7)==1) t-=t>>2;                       /* cans are a little easier to catch */
				if(t<48&&t>-48){ k&=7;
					if(k<4&&(k>1||nviews==1)) titem[it]|=0x80;
					if(k==1){ if(pcan[v]!=it){ pcan[v]=it; pfuel[v]=pfuel[v]>0xffff-23000u?0xffff:pfuel[v]+23000u; play_sfx(1); } }
					else if(k==2){ if(pnit[v]<5) pnit[v]++; play_sfx(1); }
					else if(k==3){ ptok[v]++; play_sfx(0); }
					else if(k==5&&(stg.pad_&64)){ if(pturbo[v]<40) pturbo[v]=40; pspd16[v]+=400; titem[it]|=0x80; play_sfx(2); }
					else if(k==5){ titem[it]|=0x80; if(pspd16[v]>(120<<4)){ px[v]+=(rnd()&1)?700:-700; pst[v]=px[v]&16?2:-2; pspd16[v]-=pspd16[v]>>3; play_sfx(10); } }
					else if(t<36&&t>-36){
						titem[it]|=0x80;
						if(stg.obs){ px[v]+=(rnd()&1)?500:-500; pspd16[v]-=pspd16[v]>>2; play_sfx(3); } else crash(v,90<<4); }
				}
			}
		}
			/* the divider of a split road */
		if((twid[seg]&TW_DIV)&&!pair[v]&&x<340&&x>-340){ px[v]=x>=0?400:-400; if(s16v>(200<<4)) pspd16[v]-=s16v>>3; if(!sfx_busy()) play_sfx(3); }
		/* roadside */		if((x>edge+350||x<-edge-350)&&!(twid[seg]&TW_TUN)&&!pspin[v]){ k=tscen[(u8)((ppos[v]+100)>>8)]; if((k&0x80)&&((k&2)?x>0:x<0)&&!(k&0x1c)&&((ppos[v]+100)&255)<40&&pspd16[v]>(60<<4)){ crash(v,30<<4); px[v]=x>0?edge:-edge; } }
	}
}
void OWN(void){
	u8 x=hs[v],y,t,p; u8 j=(spd[v]&&(flick&2)&&(px[v]>((s16)edgeof(pseg[v])<<4)||px[v]<-((s16)edgeof(pseg[v])<<4)))?1:0; if(pair[v]){ u8 t2=pair[v]; if(airt>30) t2>>=1; j=mul8(t2,30-t2)>>4; if(airt>30) j+=j>>1; }
	if(nviews==1){ y=156-j; if(pturbo[v]){ t=y+24+(flick&2); spr(x-13,t,184,0x11); spr(x+5,t,184,0x11); } spr(x-20,y,0,0x25);
		if((pskid[v]||j)&&!stg.wx){ spr(x-26,y+16,188,0x11); spr(x+18,y+16,188,0x11); } }
	else { y=region[v]+64-20-j; if(pturbo[v]){ spr(x-4,y+12+(flick&2),184,0x11); } spr(x-16,y,v?8:0,0x14); }
	{ s8 w=(s8)psteer[v]-1,c=tcurve[(u8)(ppos[v]>>9)]; w+=w>0?(c>0):w<0?-(c<0):0; if(!w&&spd[v]>120) w=c>2?1:c<-2?-1:0;
	if(pspin[v]){ u8 a=((44-pspin[v])>>2)&7; draw_debris(v,x,y+12); if(nviews==1) set_car_pose(v,carsel[v],a?4+a:2); else set_car_pose(v,carsel[v],(a&1)?0:4); pst[v]=0; return; }
	if((flick&1)||nviews==2){ if(pst[v]<w) pst[v]++; else if(pst[v]>w) pst[v]--; } p=pst[v]+2; }
	set_car_pose(v,carsel[v],p);
}
