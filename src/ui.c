/* Front end: title, tour, garage, course lists, course forge, options, battery save */
#include "mr.h"
#include "ui.h"
/* the driver to beat at the end of each cup; winning hands you the car */
static const char* const bossn[8]={"ROOK","MIRA","DUKE","SABLE","OTTO","VESPER","CINDER","SOL"};
static const char* const taunt[8]={"NOBODY GETS PAST ROOK.","I NEVER LIFT. DO YOU?","MORE ENGINE. MORE ANSWERS.","KEEP CLEAR OR KEEP THE DENT.","I SAVED MY NITRO FOR YOU.","THE NIGHT IS MY ROAD.","IT GETS HOT BEHIND ME.","THE SUN DOES NOT LOSE."};
static const char* const defeat[8]={"FINE. THE DOOR IS OPEN.","SO THAT IS WHAT LIFTING IS.","I NEED A BIGGER ENGINE.","GOOD. YOU HIT BACK.","I SHOULD HAVE SAVED MORE.","MORNING COMES TOO SOON.","BURNED OUT. WELL DRIVEN.","THE LONGEST DAY IS YOURS."};
static u8 owned(u8 c){ return c<2||((sv.boss>>(c-2))&1); }
static const char* const stn[5]={"TOP SPEED","POWER","GRIP","TANK","NITRO"};
static const u8 ptsv[20]={25,20,16,13,11,10,9,8,7,6,5,4,3,2,1,0,0,0,0,0};
/* ---------------------------------------------------------------- garage */
static void car_sprite(u8 c,u8 x,u8 y,u8 ps){ u8 i;
	DI; BANK2=car1_bank[c]; vcopy((const u8*)car1_addr[c]+(u16)ps*640,256*32,640);
	vaddr(0x3f00); for(i=0;i<10;i++){ VDPD=y+(i>4?16:0); PAUSE_; } VDPD=0xd0; vaddr(0x3f80); for(i=0;i<10;i++){ VDPD=x+(i>4?i-5:i)*8; PAUSE_; VDPD=i*2; PAUSE_; } EI; }
u8 x_garage(u8 pl){
	u8 c=carsel[pl],i,red=1;
	page(pl?"PLAYER 2 - CHOOSE YOUR CAR":players==2?"PLAYER 1 - CHOOSE YOUR CAR":"CHOOSE YOUR CAR");
	DI; vreg(0x0701); EI; kp=0xff;
	for(i=0;i<5;i++) ptext(5,11+i*2,stn[i]);
	for(;;){
		if(red){ red=0; txt(9,4,"              ",0); ctext(4,cars[c],0); wait_frame(); DI; vreg(0x0180|0x22); EI; car_sprite(c,108,44,2); screen_on();
			for(i=0;i<5;i++) meter(17,11+i*2,11,car_stat[c][i]+upg[i]);
			ptext(3,21,"                          "); ptext(6,6,c?">":" ");
			if(owned(c)) ctext(21,"BUTTON 1 TO DRIVE",HI); else { ptext(6,21,"BEAT        TO WIN IT"); txt(11,21,bossn[c-2],HI); } }
		key(); { static u8 t; static const u8 sw[8]={2,3,4,3,2,1,0,1}; if((++t&15)==0){ wait_frame(); car_sprite(c,108,44,sw[(t>>4)&7]); } }
		if(pl&&k==0){ /* player 2 may use either pad */ static u8 p2; u8 q=pad(1); km=q&~p2; p2=q; }
		if(km&4){ c=c?c-1:9; red=1; } if(km&8){ c=c==9?0:c+1; red=1; }
		if(km&16&&owned(c)){ carsel[pl]=c; return 1; } if(km&32) return 0;
	}
}
/* ---------------------------------------------------------------- results */
static u8 gained;
static void results(void){
	u8 i; page(res[0].retired==2?"RACE ABANDONED":"RACE RESULT"); smenu=0; play_song(SONG_RESULT);
	gained=0;
	for(i=0;i<players;i++){
		u8 x=players==1?9:2+i*15; u16 p=0;
		if(players==2) ptext(x,4,i?"PLAYER 2":"PLAYER 1");
		if(res[i].retired){ ptext(x,6,res[i].retired==3?"TOO LATE":rules?"OUT OF TIME":"OUT OF FUEL"); }
		else { p=ptsv[res[i].pos-1]; ptext(x,6,"PLACE"); num(x+9,6,res[i].pos,2,HI); ptext(x,8,"TIME"); timetxt(x+6,8,res[i].time,0);
			ptext(x,12,"FUEL"); num(x+8,12,res[i].fuel>>5,3,0); p+=res[i].fuel>>5; }
		ptext(x,10,"TOKENS"); num(x+8,10,res[i].tokens,3,0); if(players==1){ ptext(x+11,10,"/"); num(x+12,10,toktot,2,0); } p+=res[i].tokens; if(res[i].retired) p=res[i].tokens; else if(players==1&&toktot&&res[0].tokens>=toktot){ p+=10; ctext(18,"ALL TOKENS - BONUS 10",HI); }
		ptext(x,15,"POINTS"); num(x+8,15,p,3,HI); res[i].points=p;
	}
	if(players==2){ u8 w=(res[0].retired&&!res[1].retired)||(!res[1].retired&&res[1].pos<res[0].pos);
		ctext(18,(res[0].retired&&res[1].retired)?"NOBODY MADE IT":w?"PLAYER 2 WINS":"PLAYER 1 WINS",HI); }
	ctext(21,"PRESS BUTTON 1",0); show(); do key(); while(!(km&16));
}
static u8 goal_;
static u16 par(void){ return (u16)stg.base*12; }          /* target time in tenths */
void x_intro(const char*n,u8 num1){
	const u8*m; u16 q; u8 b[11],i;
	page(0); ptext(3,2,n); if(num1){ ptext(24,2,"RACE"); num(29,2,num1,1,0); }
	i=STAGE(); stage_info(i); DI; BANK2=stage_bank[i]; m=(const u8*)stage_addr[i]+48;
	VDPC=16; VDPC=0xc0; for(i=0;i<16;i++) VDPD=m[i]; m+=304;
	vaddr(0x3800+4*64); for(q=0;q<224;q++){ VDPD=*m++-211+64; VDPD=8; } vcopy(m,64*32,44*32); vreg(0x0701); EI;
	ctext(13,stg.name,0); ctext(15,crs.v[C_TYPE]?"SPRINT":"CIRCUIT - 3 LAPS",0);
	{ static const char*const wt[5]={"DRY","RAIN","SNOW","DUST","FOG"}; static const char*const sf[4]={"TARMAC","WET ROAD","DIRT","ICE"}; ptext(9,17,wt[stg.wx]); ptext(15,17,sf[stg.surf]); }
	if(trial){ ptext(6,19,"BEST"); if(sv.btime[STAGE()]) timetxt(12,19,sv.btime[STAGE()],0); else ptext(12,19,"NONE YET"); }
	else if(goal_){ ptext(3,19,"CLEAN - TOKENS - TIME"); timetxt(25,19,par(),0); }
	else { course_encode(b); ptext(9,19,"CODE"); txt(14,19,(char*)b,0); }
		ctext(21,trial?"BUTTON 1 TO CHASE THE GHOST":rules?"BUTTON 1 - BEAT THE CLOCK":"BUTTON 1 TO RACE",0); show();
	{ u16 t=0; do key(); while(!(km&16)&&++t<420); }
}
void x_run(void){ smenu=0; screen_off(); race(); results(); }
/* ---------------------------------------------------------------- world tour */
/* ---------------------------------------------------------------- championship */
static u16 cpts[7]; static u8 cord[7];
static const char*const drivers[7]={"YOU","PLAYER 2","ROOK","MIRA","DUKE","SABLE","OTTO"};
static u8 standings(u8 race){           /* add this race, sort, show. returns player 1's (or the better player's) place */
	u8 i,j,n=0,x;
	for(i=0;i<7;i++){ if(i==1&&players==1) continue; cord[n++]=i; }
	if(race){ for(i=0;i<players;i++) if(!res[i].retired&&res[i].pos) cpts[i]+=ptsv[res[i].pos-1]; for(i=0;i<5;i++) if(drv[i]&&drv[i]<=20) cpts[i+2]+=ptsv[drv[i]-1]; }
	for(i=1;i<n;i++) for(j=i;j&&cpts[cord[j]]>cpts[cord[j-1]];j--){ x=cord[j]; cord[j]=cord[j-1]; cord[j-1]=x; }
	page("CHAMPIONSHIP");
	for(i=0;i<n;i++){ x=cord[i]; num(7,5+i*2,i+1,1,x<2?HI:0); txt(10,5+i*2,x==0&&players==2?"PLAYER 1":drivers[x],x<2?HI:0); num(21,5+i*2,cpts[x],3,x<2?HI:0); if(race&&x>1&&grudge[x-2]) txt(26,5+i*2,"ANGRY",HI); }
	ctext(21,"PRESS BUTTON 1",0); show(); do key(); while(!(km&16));
	for(i=0;i<n;i++) if(cord[i]<players) return i+1; return 7;
}
static void car_sprite(u8 c,u8 x,u8 y,u8 ps);
static void podium(u8 pl,const char*cup){
	static const u8 nx[3]={13,4,21},ny[3]={11,13,15},sx_[3]={108,44,172},sy_[3]={71,87,103}; u8 i;
	smenu=0; if(pl==1) play_song(SONG_JCUP); else play_song(SONG_RESULT);
	picture(2,cup); DI; vreg(0x0701); EI;
	for(i=0;i<3;i++){ u8 x=cord[i]; if(cord[i]>=players) txt(nx[i],ny[i],drivers[x],0); }
	if(pl<=3) car_sprite(carsel[cord[pl-1]&1],sx_[pl-1],sy_[pl-1],3);
	ctext(23,pl==1?"CHAMPION - GOLD TROPHY":pl==2?"SILVER TROPHY":"BRONZE TROPHY",HI); show(); do key(); while(!(km&16)); DI; vreg(0x0700); EI;
}
static void upgrade(void){
	static const char* const it[5]={"TOP SPEED","POWER","GRIP","TANK","NITRO"}; u8 s;
	page("CUP WON - CHOOSE AN UPGRADE"); do s=vmenu(7,5,it,0,2); while(s==255||sv.up[s]>=4); sv.up[s]++; upg[s]=sv.up[s];
}
static const u8 mapx[8]={36,76,32,108,142,100,192,208},mapy[8]={104,50,24,20,68,96,96,28};
static void mapinfo(u8 c,u8*done){
	txt(3,18,"                            ",0); txt(3,20,"                            ",0); txt(3,18,theme_name[c],HI);
	{ u8 k=done[c]; txt(18,18,k==3?"GOLD":k==2?"SILVER":k?"BRONZE":"NOT WON YET",0); }
	{ u8 i,x=3; for(i=0;i<4;i++){ ptext(x,20,"R"); num(x+1,20,i+1,1,0); num(x+3,20,sv.best[c*4+i],2,0); x+=7; } }
}
/* the car and words of a rival before and after a duel */
static void face(u8 b,const char*head,const char*say){
	page(head); DI; vreg(0x0701); EI; ctext(6,bossn[b],HI); ctext(8,cars[b+2],0); car_sprite(b+2,108,76,3); ctext(16,say,0); ctext(21,"PRESS BUTTON 1",0); show(); do key(); while(!(km&16)); DI; vreg(0x0700); EI; }
static u8 better(void){ return (players==2&&(res[0].retired||(!res[1].retired&&res[1].pos<res[0].pos)))?1:0; }
static void bossrace(u8 c){
	u8 i;
	do{
		face(c,"THE CHALLENGE",taunt[c]);
		course_preset(0,c*4+3); crs.v[C_SEED]^=0x55; crs.v[C_TYPE]=1; crs.v[C_LEN]=4; boss=c+1; rules=0; intro("ONE ON ONE",0); smenu=0; screen_off(); race(); boss=0;
		i=better();
		if(!res[i].retired&&res[i].pos==1){ sv.boss|=1<<c; sv_store(); play_song(SONG_JDUEL); face(c,"YOU WIN THE CAR",defeat[c]); carsel[i]=c+2; return; }
		page("NOT THIS TIME"); ctext(8,"THE CUP IS STILL YOURS",0); ctext(12,"1 TRY AGAIN   2 LATER",HI); show(); do key(); while(!(km&48));
	}while(km&16);
}
static u8 goals(void){ u8 i,n=0,b; for(i=0;i<32;i++) for(b=sv.goal[i];b;b>>=1) n+=b&1; return n; }
static void goalpage(u8 n){                /* bonus goals of one tour race */
	u8 g=0,o=sv.goal[n],i; static const char*const t[3]={"NO CRASHES","EVERY TOKEN","TARGET TIME"};
	if(res[0].retired) return; stage_info(n);
	if(!pcrash[0]) g|=1; if(toktot&&res[0].tokens>=toktot) g|=2; if(res[0].time<=par()) g|=4;
	sv.goal[n]|=g; page("BONUS GOALS"); ctext(4,stg.name,0);
	for(i=0;i<3;i++){ ptext(6,8+i*3,t[i]); txt(20,8+i*3,(g>>i)&1?((o>>i)&1?"AGAIN":"NEW"):((o>>i)&1?"DONE":"MISSED"),((g&~o)>>i)&1?HI:0); }
	ptext(6,18,"GOALS SO FAR"); i=goals(); num(20,18,i,2,HI); ptext(22,18,"/96"); ctext(21,"PRESS BUTTON 1",0); show(); do key(); while(!(km&16));
	while(sv.gift<i/24){ sv.gift++; for(i=0;i<5&&sv.up[i]>=4;i++); if(i<5) upgrade(); i=goals(); }
	sv_store();
}
static void tour(void){
	u8 c=0,i,r,best,t=0; u8*done=sv.cupdone; static const char*const wh[2]={"SOLSTICE TOUR","MIRROR TOUR"};
	mirror=0;
	for(i=0;i<8&&sv.cupdone[i];i++);
	if(i==8){ mx=0; page("WHICH WAY ROUND"); i=vmenu(9,2,wh,0,3); if(i==255) return; if(i){ mirror=1; done=sv.mcup; } }
	while(c<7&&done[c]) c++;
	for(;;){
		mx=0; picture(1,mirror?wh[1]:"WORLD TOUR"); DI; vreg(0x0701); BANK2=ITEMS_BANK; vcopy(ITEMS+320,256*32,128); EI;
		ptext(3,22,"POINTS"); num(10,22,sv.total,4,0); ptext(17,22,"GOALS"); num(23,22,goals(),2,0); ptext(25,22,"/96"); mapinfo(c,done); sprite16(mapx[c],mapy[c],0);
		show();
		for(;;){ key(); if((++t&15)==0){ wait_frame(); sprite16(mapx[c],(t&16)?mapy[c]:mapy[c]-3,0); } i=c; if(km&5&&i) i--; if(km&10&&i<7&&done[i]) i++;
			if(i!=c){ c=i; mapinfo(c,done); wait_frame(); sprite16(mapx[c],mapy[c],0); } if(km&48) break; }
		if(km&32) break;
		if(!garage(0)) continue; if(players==2&&!garage(1)) continue;
		for(i=0;i<7;i++) cpts[i]=0; for(i=0;i<5;i++) grudge[i]=0; best=1; rules=0;
		if(!((sv.boss>>c)&1)) face(c,"WAITING AT THE FINISH",taunt[c]);
		for(r=0;r<4;r++){
			course_preset(0,c*4+r); if(mirror&&crs.v[C_DIFF]<6) crs.v[C_DIFF]+=2;
			goal_=players==1&&!mirror; intro(theme_name[c],r+1); goal_=0; run();
			i=better();
			if(res[i].retired||res[i].pos>5){ page("FINISH IN THE TOP FIVE"); ctext(9,"YOU MUST PLACE FIFTH OR BETTER",0); ctext(12,"1 RETRY   2 LEAVE THE CUP",HI); show(); do key(); while(!(km&48)); if(km&32){ best=0; break; } r--; continue; }
			if(!mirror){ u16 b=res[i].points,*q=&sv.best[c*4+r]; if(b>*q){ sv.total+=b-*q; *q=b; } } sv_store();
			if(players==1&&!mirror) goalpage(c*4+r);
			best=standings(1);
		}
		if(best){ u8 m=best==1?3:best==2?2:1,first=!done[c]; if(!mirror&&first) upgrade(); if(m>done[c]) done[c]=m; sv_store();
			podium(best,theme_name[c]); if(!((sv.boss>>c)&1)) bossrace(c);
			if(c==7&&first) ending(); if(c<7) c++; }
		menu_song();
	}
	mirror=0;
}
/* ---------------------------------------------------------------- head to head: two players, no rivals, five courses */
static void headtohead(void){
	u8 p=players,w[2],n,i; w[0]=w[1]=0; players=2;
	if(garage(0)&&garage(1)){
		srnd(frames|((u16)frames<<8));
		for(n=0;n<9&&w[0]<3&&w[1]<3;n++){
			course_preset(0,rnd()&31); crs.v[C_SEED]=(u8)rnd(); crs.v[C_LEN]=1+(rnd()&3); duel=1; rules=0; intro("FIRST TO THREE WINS",n+1); smenu=0; screen_off(); race(); duel=0;
			if(res[0].retired==2) break;
			i=better(); if(!(res[0].retired&&res[1].retired)) w[i]++;
			play_song(SONG_RESULT); page("HEAD TO HEAD"); ctext(5,(res[0].retired&&res[1].retired)?"NOBODY MADE IT":i?"PLAYER 2 WINS THE RACE":"PLAYER 1 WINS THE RACE",0);
			ptext(8,9,"PLAYER 1"); num(20,9,w[0],1,HI); ptext(8,12,"PLAYER 2"); num(20,12,w[1],1,HI);
			if(w[0]==3||w[1]==3) ctext(16,w[0]==3?"PLAYER 1 TAKES THE MATCH":"PLAYER 2 TAKES THE MATCH",HI); ctext(21,"PRESS BUTTON 1",0); show(); do key(); while(!(km&16));
		}
	}
	players=p; menu_song();
}
/* ---------------------------------------------------------------- time trial: every tour course, alone against your own best drive */
#define GH ((volatile u8*)0x8200)
static const char* medal(u16 t,u8 b){ u16 q=(u16)b*10; return !t?"      ":t<=q-(q>>5)?"GOLD  ":t<=q+(q>>4)?"SILVER":t<=q+(q>>2)?"BRONZE":"      "; }
static void timetrial(void){
	static u8 s; u8 i,p=players,g; u16 b;
	players=1;
	for(;;){
		page("TIME TRIAL"); i=(s>>3)<<3; ptext(3,21,"LEFT RIGHT FOR MORE PLACES");
		for(g=0;g<8;g++){ stage_info(i+g); txt(4,4+g*2,stg.name,i+g==s?HI:0); if(sv.btime[i+g]){ timetxt(18,4+g*2,sv.btime[i+g],0); ptext(25,4+g*2,medal(sv.btime[i+g],stg.base)); } else ptext(18,4+g*2,"-:--.-"); }
		show(); 
		for(;;){ key(); g=s; if(km&1) s=(s-1)&31; if(km&2) s=(s+1)&31; if(km&4) s=(s-8)&31; if(km&8) s=(s+8)&31; if(km&48) break;
			if(g!=s){ if((g>>3)!=(s>>3)) break; stage_info(g); txt(4,4+(g&7)*2,stg.name,0); stage_info(s); txt(4,4+(s&7)*2,stg.name,HI); } }
		if(km&32) break; if(!(km&16)) continue;
		if(!garage(0)) continue;
		do{
			course_preset(0,s); b=(u16)mul8(s,240); ghost_ok=sv.btime[s]!=0; 
			DI; SRAMC=8; for(i=0;i<240;i++) ghost[i]=GH[b+i]; SRAMC=0; EI;
			trial=1; rules=0; intro("TIME TRIAL",0); smenu=0; screen_off(); race();
			page("TIME TRIAL"); stage_info(s); ctext(5,stg.name,0); { u16 q=(u16)stg.base*10; ptext(8,14,"GOLD"); timetxt(15,14,q-(q>>5),0); ptext(8,15,"SILVER"); timetxt(15,15,q+(q>>4),0); ptext(8,16,"BRONZE"); timetxt(15,16,q+(q>>2),0); if(!res[0].retired) ctext(10,medal(res[0].time,stg.base),HI); }
			if(res[0].retired) ctext(9,"NOT FINISHED",0); else { ptext(8,9,"TIME"); timetxt(15,9,res[0].time,HI);
				if(!sv.btime[s]||res[0].time<sv.btime[s]){ sv.btime[s]=res[0].time; ctext(12,"A NEW BEST - GHOST SAVED",HI); DI; SRAMC=8; for(i=0;i<240;i++) GH[b+i]=grec[i]; SRAMC=0; EI; sv_store(); }
				else { ptext(8,12,"BEST"); timetxt(15,12,sv.btime[s],0); } }
			trial=0; ctext(19,"1 AGAIN   2 OTHER PLACES",0); show(); do key(); while(!(km&48));
		}while(km&16);
		menu_song();
	}
	players=p; 
}
/* ---------------------------------------------------------------- endurance: random courses until you miss the top five */
static void endurance(void){
	u8 n=0,i; 
	if(!garage(0)) return; if(players==2&&!garage(1)) return;
	srnd(frames|((u16)frames<<8)); 
	for(;;){
		u16 q=seed; srnd(q+frames); rnd(); course_preset(0,rnd()&31); crs.v[C_SEED]=(u8)rnd(); crs.v[C_DIFF]=n>13?7:n>>1; crs.v[C_LEN]=2+(rnd()&3); 
		rules=0; intro("ENDURANCE",(n%9)+1); run();
		i=(players==2&&(res[0].retired||(!res[1].retired&&res[1].pos<res[0].pos)))?1:0;
		if(res[i].retired||res[i].pos>5) break; if(n<99) n++;
	}
	page("ENDURANCE OVER"); ptext(6,8,"RACES SURVIVED"); num(22,8,n,2,HI); if(n>sv.endur){ sv.endur=n; sv_store(); ctext(14,"A NEW RECORD",HI); } ptext(6,11,"RECORD"); num(22,11,sv.endur,2,0);
	ctext(20,"PRESS BUTTON 1",0); show(); do key(); while(!(km&16)); menu_song();
}
static void title(void){
	u16 i,t; const u8*m;
	screen_off(); DI; vreg(0x0006); vreg(0x02ff); vreg(0x05ff); vreg(0x0707); vreg(0x0800); vreg(0x0900); vreg(0x0aff); vset(0x3f00,0xd0,64);
	BANK2=TITLE_TILES_BANK; vcopy(TITLE_TILES,0,320*32);
	BANK2=FONT_BANK; vcopy(FONT,320*32,FONT_TILES*32);
	BANK2=TITLE_MAP_BANK; m=TITLE_MAP; VDPC=0; VDPC=0xc0; for(i=0;i<32;i++) VDPD=m[i&15]; vcopy(m+16,0x3800,1536); EI;
	tbase=320; play_song(SONG_TITLE); smenu=0; show(); kp=0xff; t=0;
	for(;;){ key(); t++; if((t&31)==0) txt(2,21,(t&32)?"PRESS BUTTON 1":"              ",0); if(km&16){ demo=0; break; }
		if(t>2400){ demo=1; course_preset(0,(u8)(frames&31)); players=1; carsel[0]=frames%10; screen_off(); play_song(0); race(); demo=0; carsel[0]=0; title(); return; } }
	sv.lst[0][0]=sv.lst[0][0];
}
void ui_main(void){
	static const char* const it2[2][10]={{"WORLD TOUR","TIME TRIAL","ENDURANCE","HEAD TO HEAD","COURSE LISTS","COURSE FORGE","PLAYERS - 1","OPTIONS","HOW TO PLAY","TROPHY ROOM"},{"WORLD TOUR","TIME TRIAL","ENDURANCE","HEAD TO HEAD","COURSE LISTS","COURSE FORGE","PLAYERS - 2","OPTIONS","HOW TO PLAY","TROPHY ROOM"}};
	u8 s=0;
	psg_quiet(); DI; vreg(0x0006); vreg(0x01a0); EI; detect_pal(); sv_load(); course_preset(1,0);
	title();
	for(;;){
		menu_song(); mx=2; picture(0,0); txt(2,2,"TURBO SOLSTICE",HI); s=vmenu(4,10,it2[players-1],s,2); mx=0;
		switch(s){ case 0: tour(); break; case 1: timetrial(); break; case 2: endurance(); break; case 3: headtohead(); break; case 4: lists(); break; case 5: forge(); break; case 6: players^=3; break; case 7: options(); break; case 8: howto(); break; case 9: trophies(); break; default: s=0; title(); }
	}
}
