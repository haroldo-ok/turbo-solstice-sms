/* second half of the menus, bank 3: course forge, course lists, options, ending */
#include "mr.h"
#include "ui.h"
/* ---------------------------------------------------------------- course forge */
static const char* const dial[C_N]={"TYPE","SCENERY","CURVES","SHARPNESS","LENGTH","HILLS","STEEPNESS","ROADSIDE","SCATTER","OBSTACLES","DIFFICULTY","SEED","PLACE"};
static u8 fsel;
static void dialv(u8 i){
	u8 y=4+i,v=crs.v[i]; txt(3,y,dial[i],i==fsel?HI:0); 
	if(i==C_TYPE) txt(15,y,v?"SPRINT ":"CIRCUIT",0);
	else if(i==C_THEME){ txt(15,y,"             ",0); txt(15,y,theme_name[v],0); }
	else if(i==C_SEED) num(15,y,v,3,0);
	else if(i==C_VAR){ txt(15,y,"              ",0); stage_info(STAGE()); txt(15,y,stg.name,0); }
	else { meter(15,y,cmax[i],v); num(24,y,(u16)v*100/cmax[i],3,0); txt(27,y,"%",0); }
}
static void codeline(void){ u8 b[11]; course_encode(b); txt(13,18,(char*)b,HI); }
static u8 entry[11];
static u8 code_entry(u8 y){ /* edit ten letters on the pad */
	static const char al[33]="ABCDEFGHJKLMNPQRSTUVWXYZ23456789"; u8 p=0,i,j; 
	for(i=0;i<10;i++) if(!entry[i]) entry[i]='A'; entry[10]=0;
	for(;;){
		txt(11,y,(char*)entry,0); nb[0]=entry[p]; nb[1]=0; txt(11+p,y,nb,HI);
		do key(); while(!km);
		for(j=0;al[j]!=entry[p];j++);
		if(km&1) entry[p]=al[(j+1)&31]; if(km&2) entry[p]=al[(j-1)&31];
		if(km&4&&p) p--; if(km&8&&p<9) p++;
		if(km&32) return 0;
		if(km&16){ if(course_decode(entry)) return 1; txt(9,y+2,"NOT A VALID CODE",HI); play_sfx(3); }
	}
}
void x_forge(void){
	u8 i,s,a=0; static const char* const act[4]={"TEST DRIVE","ENTER CODE","ADD TO LIST","SHUFFLE SEED"};
	for(;;){
		page("COURSE FORGE"); for(i=0;i<C_N;i++) dialv(i); ptext(5,18,"CODE"); codeline();
		for(i=0;i<4;i++) txt(i&1?17:3,20+(i>>1),act[i],fsel==C_N+i?HI:0);
		show();
		for(;;){
			key(); if(!km) continue; s=fsel;
			if(km&1) fsel=fsel?fsel-1:C_N+3; if(km&2) fsel=fsel==C_N+3?0:fsel+1;
			if(s<C_N){
				if(km&8){ if(crs.v[s]<cmax[s]) crs.v[s]++; else if(s<2||s==C_VAR) crs.v[s]=0; if(s==C_THEME) dialv(C_VAR); codeline(); }
				if(km&4){ if(crs.v[s]) crs.v[s]--; else if(s<2||s==C_VAR) crs.v[s]=cmax[s]; if(s==C_THEME) dialv(C_VAR); codeline(); }
				dialv(s);
			} else if(s!=fsel) txt((s-C_N)&1?17:3,20+((s-C_N)>>1),act[s-C_N],0);
			if(fsel<C_N) dialv(fsel); else txt((fsel-C_N)&1?17:3,20+((fsel-C_N)>>1),act[fsel-C_N],HI);
			if(km&32) return;
			if(km&16&&fsel>=C_N){
				a=fsel-C_N;
				if(a==0){ rules=0; if(!garage(0)) break; if(players==2&&!garage(1)) break; run(); menu_song(); break; }
				if(a==1){ course_encode(entry); page("ENTER COURSE CODE"); ctext(6,"PAD CHANGES AND MOVES",0); show(); code_entry(10); break; }
				if(a==2){ if(sv.lstn<9){ course_pack(sv.lst[sv.lstn++]); sv_store(); txt(8,22,"ADDED AS COURSE",HI); num(24,22,sv.lstn,1,HI); } else txt(8,22,"MY LIST IS FULL",HI); }
				if(a==3){ srnd(frames+((u16)crs.v[C_SEED]<<8)); rnd(); crs.v[C_SEED]=(u8)rnd(); dialv(C_SEED); codeline(); }
			}
		}
	}
}
/* ---------------------------------------------------------------- course lists */
static const u8 llen[4]={0,6,9,12};
static void list_run(u8 l){
	u8 i,n=l?llen[l]:sv.lstn; u16 tot[2]; tot[0]=tot[1]=0; if(!n) return;
	if(!garage(0)) return; if(players==2&&!garage(1)) return;
	for(i=0;i<n;i++){
		if(l) course_preset(l,i); else course_unpack(sv.lst[i]);
		intro(l==1?"EASY LIST":l==2?"MEDIUM LIST":l==3?"HARD LIST":"MY LIST",i+1); run();
		tot[0]+=res[0].points; tot[1]+=res[1].points;
		if(res[0].retired==2) break;
		/* against the clock one finisher takes both players through */
		if(res[0].retired&&(players==1||res[1].retired)){ page("LIST OVER"); goto fin; }
	}
	page(i==n?"LIST COMPLETE":"LIST OVER");
fin:	ptext(9,8,"PLAYER 1"); num(19,8,tot[0],4,HI); if(players==2){ ptext(9,10,"PLAYER 2"); num(19,10,tot[1],4,HI); }
	ctext(16,"PRESS BUTTON 1",0); show(); do key(); while(!(km&16)); menu_song();
}
static void mylist(void){
	u8 i,s=0; 
	for(;;){
		page("MY LIST"); 
		for(i=0;i<9;i++){ num(5,4+i*2-(i>4?0:0),i+1,1,0); }
		for(i=0;i<9;i++){ if(i<sv.lstn){ course c; u8 b[11]; c=crs; course_unpack(sv.lst[i]); course_encode(b); txt(8,4+i*2,(char*)b,i==s?HI:0); stage_info(STAGE()); txt(19,4+i*2,stg.name,0); crs=c; } else txt(8,4+i*2,"----------",i==s?HI:0); }
		ctext(22,"1 CODE - LEFT DELETE - 2 BACK",0); show();
		for(;;){ key(); if(!km) continue; i=s; if(km&1&&s) s--; if(km&2&&s<8&&s<sv.lstn) s++;
			if(km&32) return;
			if(km&4&&s<sv.lstn){ for(i=s;i+1<sv.lstn;i++) copyb(sv.lst[i],sv.lst[i+1],5); sv.lstn--; sv_store(); break; }
			if(km&16){ course c; c=crs; if(s<sv.lstn){ course_unpack(sv.lst[s]); course_encode(entry); } page("ENTER COURSE CODE"); show(); if(code_entry(10)){ course_pack(sv.lst[s]); if(s==sv.lstn) sv.lstn++; sv_store(); } crs=c; break; }
			if(i!=s) break; }
	}
}
void x_lists(void){
	static const char* const it[5]={"EASY - 6 COURSES","MEDIUM - 9 COURSES","HARD - 12 COURSES","DRIVE MY LIST","EDIT MY LIST"}; u8 s=0,r;
	static const char* const rl[2]={"RACE THE RIVALS","BEAT THE CLOCK"};
	for(;;){
		page("COURSE LISTS"); s=vmenu(6,5,it,s,3); if(s==255) return;
		if(s==4){ mylist(); continue; }
		page("RULES"); r=vmenu(9,2,rl,0,3); if(r==255) continue; rules=r; list_run(s==3?0:s+1); rules=0;
	}
}
static void soundtest(void){
	static const char*const n[30]={"FIRST LIGHT","PIT WALL","SALT AIR OVERDRIVE","REDLINE AT DUSK","GLASS BOULEVARD","THIN AIR","LANTERNS IN THE PINES","RED ROCK RADIO","ONE SIXTH OF A G","CINDER RUN","PARASOL PARADE","TIDE CHASER","DUST DEVIL","CANYON ECHO","SAWTOOTH REEL","FOG ON THE LAKE","BELLS AT NINETY","GREEN FIRE","MIDNIGHT ARCADE","ROOFTOP RUN","BLACK UMBRELLA","TURBINE","MAGMA HEART","TEMPLE DRUMS","DUST AND STARS","HOMEWARD ORBIT","ONE ON ONE","CUP FANFARE","DUEL FANFARE","COOLING DOWN"};
	u8 s=0,o=opt_music;
	page("SOUND TEST"); ctext(17,"LEFT RIGHT CHOOSES",0); ctext(19,"1 PLAY   2 BACK",0); show();
	for(;;){ txt(1,10,"                              ",0); ctext(10,n[s],HI); num(14,8,s+1,2,0); do key(); while(!(km&60)); if(km&32) break;
		if(km&4) s=s?s-1:29; if(km&8) s=s==29?0:s+1; if(km&16){ opt_music=1; play_song(s+1); } }
	opt_music=o; smenu=0; menu_song();
}
void x_options(void){
	u8 s=0; const char*it[9]; static const char*const rl[3]={"2P FINISH - 45 SECONDS  ","2P FINISH - NO TIME LIMIT","2P FINISH - FIRST HOME  "};
	static const char*const df[3]={"DIFFICULTY - EASY  ","DIFFICULTY - NORMAL","DIFFICULTY - HARD  "}; static const char*const sr[3]={"STEERING - GENTLE","STEERING - NORMAL","STEERING - SHARP "};
	it[7]="SOUND TEST"; it[8]="CLEAR SAVE DATA";
	for(;;){
		it[0]=opt_music?"MUSIC ON ":"MUSIC OFF"; it[1]=opt_eng?"ENGINE SOUND ON ":"ENGINE SOUND OFF"; it[2]=opt_man?"GEARS MANUAL   ":"GEARS AUTOMATIC"; it[3]=opt_auto?"AUTO THROTTLE ON ":"AUTO THROTTLE OFF"; it[4]=rl[opt_rule]; it[5]=df[opt_diff]; it[6]=sr[opt_steer];
		page("OPTIONS"); s=vmenu(4,9,it,s,2);
		if(s==0){ opt_music^=1; smenu=0; menu_song(); } else if(s==1) opt_eng^=1; else if(s==2) opt_man^=1; else if(s==3) opt_auto^=1; else if(s==4) opt_rule=opt_rule==2?0:opt_rule+1;
		else if(s==5) opt_diff=opt_diff==2?0:opt_diff+1; else if(s==6) opt_steer=opt_steer==2?0:opt_steer+1; else if(s==7){ soundtest(); continue; }
		else if(s==8){ static const char* const yn[2]={"NO","YES - ERASE IT"}; page("ERASE EVERYTHING"); if(vmenu(9,2,yn,0,3)==1){ sv.magic[0]=0; sv_store(); sv_load(); } continue; }
		else return;
		sv.opt=opt_music|(opt_auto<<1)|(opt_eng<<2)|(opt_man<<3)|(opt_rule<<4); sv.purse=(opt_diff|(opt_steer<<2))^5; sv_store();
	}
}
/* ---------------------------------------------------------------- how to play: pages of text kept in a data bank */
void x_howto(void){
	u8 n=0,y; const u8*p; char l[30]; u8 i;
	for(;;){
		page("HOW TO PLAY"); num(25,2,n+1,2,0); ptext(27,2,"/"); num(28,2,HOWTO_N,2,0);
		BANK2=HOWTO_BANK; p=HOWTO; for(y=n;y;) if(*p++==255) y--;
		for(y=5;*p!=255;y+=2){ BANK2=HOWTO_BANK; i=0; { u8 h=*p=='*'; if(h) p++; while(*p) l[i++]=*p++; p++; l[i]=0; if(i) txt(3,y,l,h?HI:0); } }
		ctext(22,"LEFT RIGHT TURN PAGE   2 BACK",0); show();
		for(;;){ key(); if(km&32) return; if(km&24){ if(++n==HOWTO_N) n=0; break; } if(km&4){ n=n?n-1:HOWTO_N-1; break; } }
	}
}
/* ---------------------------------------------------------------- trophy room */
static void cup(u8 x,u8 y,u8 k){ u8 r; u16 t=64+k*6; for(r=0;r<3;r++){ at(x,y+r); VDPD=(u8)t; PAUSE_; VDPD=t>>8; PAUSE_; t++; VDPD=(u8)t; PAUSE_; VDPD=t>>8; t++; EI; } }
void x_trophies(void){
	u8 i,x,y,g[3]; u16 q,t; static const char*const up[5]={"SPEED","POWER","GRIP","TANK","NITRO"};
	page("TROPHY ROOM"); DI; BANK2=CUPS_BANK; vcopy(CUPS+16,64*32,24*32); VDPC=1; VDPC=0xc0; for(i=1;i<13;i++) VDPD=CUPS[i]; EI;
	for(i=0;i<8;i++){ x=(i&1)?16:1; y=4+(i>>1)*4; cup(x,y,sv.cupdone[i]); cup(x+2,y,sv.mcup[i]); txt(x+5,y,theme_name[i],sv.cupdone[i]?HI:0); ptext(x+5,y+2,((sv.boss>>i)&1)?cars[i+2]:"NO CAR"); }
	ctext(20,"LEFT CUP TOUR - RIGHT MIRROR",0); ctext(22,"PRESS BUTTON 1",0); show(); do key(); while(!(km&48)); if(km&32) return;
	g[0]=g[1]=g[2]=0; for(i=0;i<32;i++){ t=sv.btime[i]; if(t){ stage_info(i); q=(u16)stg.base*10; if(t<=q-(q>>5)) g[0]++; else if(t<=q+(q>>4)) g[1]++; else if(t<=q+(q>>2)) g[2]++; } }
	page("RECORDS"); ptext(4,5,"TOUR POINTS"); num(24,5,sv.total,4,HI);
	x=0; for(i=0;i<32;i++) for(y=sv.goal[i];y;y>>=1) x+=y&1; ptext(4,7,"BONUS GOALS OF 96"); num(26,7,x,2,HI);
	ptext(4,9,"TIME TRIAL GOLD"); num(26,9,g[0],2,HI); ptext(4,10,"TIME TRIAL SILVER"); num(26,10,g[1],2,HI); ptext(4,11,"TIME TRIAL BRONZE"); num(26,11,g[2],2,HI);
	ptext(4,13,"ENDURANCE RECORD"); num(26,13,sv.endur,2,HI); ptext(4,15,"UPGRADES"); for(i=0;i<5;i++){ ptext(14,15+i,up[i]); meter(24,15+i,4,sv.up[i]); }
	ctext(22,"PRESS BUTTON 1",0); show(); do key(); while(!(km&48));
}

/* ---------------------------------------------------------------- the end */
void x_ending(void){
	static const char*const c[12]={"THE LONGEST DAY","EIGHT CUPS  THIRTY TWO ROADS","","TURBO SOLSTICE","","THE RIVALS","ROOK  MIRA  DUKE  SABLE","OTTO  VESPER  CINDER  SOL","","THE MIRROR TOUR IS OPEN","","THANK YOU FOR DRIVING"};
	u8 i; u16 t; play_song(SONG_TITLE); smenu=0;
	picture(3,0); show(); for(t=0;t<150;t++) key();
	for(i=0;i<12;i+=1){ if(!c[i][0]) continue; txt(1,20,"                              ",0); ctext(20,c[i],(i==3)?HI:0); for(t=0;t<170;t++){ key(); if(km&16) break; } }
	do key(); while(!(km&16));
}
