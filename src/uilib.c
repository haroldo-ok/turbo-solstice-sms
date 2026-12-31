/* menu helpers shared by both menu banks; they live in the fixed bank */
#include "mr.h"
extern const char* const cars[10];
u8 mx,opt_auto; save sv;
const char* const cars[10]={"KESTREL","MARLIN","HORNET","BISON","SALAMANDER","NIGHTJAR","TEMPEST","ATLAS","BANSHEE","SOLARIS"};
u16 tbase; u8 k,kp,km;
#define HI 0x0800
#define PAUSE_ __asm__("nop\nnop\nnop\nnop")
#define SRAM ((volatile u8*)0x8000)
void at(u8 x,u8 y){ DI; vaddr(0x3800+((u16)y<<6)+((u16)x<<1)); }
void txt(u8 x,u8 y,const char*s,u16 attr){ u16 t; at(x,y); while(*s){ t=tbase+ascii[*s++-32]+attr; VDPD=(u8)t; PAUSE_; VDPD=t>>8; } EI; }
void ptext(u8 x,u8 y,const char*s){ txt(x,y,s,0); }
void ctext(u8 y,const char*s,u16 a){ u8 n=0; if(mx){ txt(mx,y,s,a); return; } while(s[n]) n++; txt((33-n)>>1,y,s,a); }
void cell(u8 x,u8 y,u8 t){ u16 q=tbase+FONT_ICONS+t; at(x,y); VDPD=(u8)q; PAUSE_; VDPD=q>>8; EI; }
char nb[8];
void num(u8 x,u8 y,u16 v,u8 w,u16 a){ nb[w]=0; do{ nb[--w]='0'+v%10; v/=10; }while(w&&v); while(w) nb[--w]=' '; txt(x,y,nb,a); }
void timetxt(u8 x,u8 y,u16 t,u16 a){ /* tenths */ u16 s=t/10; nb[0]='0'+(u8)(s/60); nb[1]=':'; s%=60; nb[2]='0'+(u8)(s/10); nb[3]='0'+(u8)(s%10); nb[4]='.'; nb[5]='0'+(u8)(t%10); nb[6]=0; txt(x,y,nb,a); }
void meter(u8 x,u8 y,u8 n,u8 v){ u8 i; for(i=0;i<n;i++) cell(x+i,y,i<v?0:2); }
u8 key(void){ /* newly pressed, with repeat on directions */
	static u8 rep; wait_frame(); k=pad(0); km=k&~kp;
	if(k&15&&k==kp){ if(++rep>14){ km|=k&15; rep=11; } } else rep=0;
	kp=k; if(km&15) play_sfx(8); if(km&48) play_sfx(9); return km; }
u8 smenu;   /* menu song playing? */
void menu_song(void){ if(!smenu){ smenu=1; play_song(SONG_MENU); } }
void page(const char*title){
	u8 i; static const u8 pal[4]={0x10,0x24,0x20,0x34};
	screen_off(); DI;
	vreg(0x0026); vreg(0x02ff); vreg(0x05ff); vreg(0x06ff); vreg(0x0700); vreg(0x0800); vreg(0x0900); vreg(0x0aff);
	vset(0,0,0x3f00); vset(0x3f00,0xd0,64);
	BANK2=stage_bank[0]; VDPC=16; VDPC=0xc0; for(i=0;i<16;i++) VDPD=((const u8*)stage_addr[0])[48+i];
	VDPC=0; VDPC=0xc0; VDPD=0x10; for(i=1;i<15;i++) VDPD=i==13?0x15:pal[i&3]; VDPD=0x3f;
	VDPC=16; VDPC=0xc0; VDPD=0x10; VDPC=16+15; VDPC=0xc0; VDPD=0x0f;
	BANK2=FONT_BANK; vcopy(FONT,32,FONT_TILES*32); 
	/* two-tone stripe tile */
	vaddr(60*32); for(i=0;i<8;i++){ u8 b=(i&2)?0x0f:0xf0; VDPD=b; VDPD=b; VDPD=b; VDPD=b; }
	vaddr(0x3800); for(i=0;i<32;i++){ VDPD=60; VDPD=0; } vaddr(0x3800+23*64); for(i=0;i<32;i++){ VDPD=60; VDPD=0; }
	vaddr(0x3800+64); { u16 q; for(q=0;q<22*32;q++){ VDPD=1; VDPD=0; } }
	EI; tbase=1; if(title) ctext(2,title,HI);
	kp=0xff;
}
void show(void){ screen_on(); }
/* a page with a picture behind it */
void picture(u8 n,const char*title){
	const u8*m; u8 i; page(0); DI; BANK2=picmap_bank[n]; m=(const u8*)picmap_addr[n];
	VDPC=0; VDPC=0xc0; for(i=0;i<16;i++) VDPD=m[i]; i=m[16]; m+=17;
	{ u16 q; vaddr(0x3800); for(q=0;q<768;q++){ VDPD=*m++; VDPD=0; } }
	BANK2=pictile_bank[n]; vcopy((const u8*)pictile_addr[n],64*32,(u16)i<<5); EI;
	if(title) ctext(1,title,HI);
}
void sprite16(u8 x,u8 y,u8 t){ DI; vaddr(0x3f00); VDPD=y; PAUSE_; VDPD=y; PAUSE_; VDPD=0xd0; vaddr(0x3f80); VDPD=x; PAUSE_; VDPD=t; PAUSE_; VDPD=x+8; PAUSE_; VDPD=t+2; EI; }
/* ---------------------------------------------------------------- vertical menu */
u8 vmenu_(u8 y,u8 n,const char**it,u8 sel,u8 dy){
	u8 i; for(i=0;i<n;i++) ctext(y+i*dy,it[i],i==sel?HI:0);
	show();
	for(;;){ key(); i=sel; if(km&1) i=i?i-1:n-1; if(km&2) i=i+1==n?0:i+1;
		if(i!=sel){ ctext(y+sel*dy,it[sel],0); sel=i; ctext(y+sel*dy,it[sel],HI); }
		if(km&16) return sel; if(km&32) return 255; }
}
/* ---------------------------------------------------------------- battery save */
#define PART1 ((u16)&sv.sum-(u16)&sv)      /* everything the first released saves had */
static u8 sumsv(u16 n){ u8 s=0x5b,*p=(u8*)&sv; u16 i; for(i=0;i<n;i++) s=((s<<1)|(s>>7))+p[i]; return s; }
void sv_store(void){ u16 i; sv.sum=sumsv(PART1); sv.sum2=sumsv(sizeof(save)-1); DI; SRAMC=8; for(i=0;i<sizeof(save);i++) SRAM[i]=((u8*)&sv)[i]; SRAMC=0; EI; }
void sv_load(void){ u16 i; u8 b[5];
	DI; SRAMC=8; for(i=0;i<sizeof(save);i++) ((u8*)&sv)[i]=SRAM[i]; SRAMC=0; EI;
	if(sv.magic[0]!='T'||sv.magic[1]!='S'||sv.magic[2]!='2'||sumsv(PART1)!=sv.sum){
		for(i=0;i<sizeof(save);i++) ((u8*)&sv)[i]=0;
		sv.magic[0]='T'; sv.magic[1]='S'; sv.magic[2]='2'; sv.opt=1|4;
		for(i=0;i<9;i++){ course_preset(1,(u8)i); course_pack(b); copyb(sv.lst[i],b,5); } sv.lstn=3;
	}
	if(sumsv(sizeof(save)-1)!=sv.sum2){             /* save from an earlier version: keep it, start the new parts */
		u8*p=(u8*)&sv.boss; for(i=0;i<sizeof(save)-PART1-1;i++) p[i]=0;
		for(i=0;i<8;i++) if(sv.cupdone[i]) sv.boss|=1<<i;
	}
	{ u8 q=(u8)sv.purse^5; opt_diff=q&3; opt_steer=(q>>2)&3; if(opt_diff>2) opt_diff=1; if(opt_steer>2) opt_steer=1; }
	opt_rule=(sv.opt>>4)&3;
	opt_music=sv.opt&1; opt_auto=(sv.opt>>1)&1; opt_eng=(sv.opt>>2)&1; opt_man=(sv.opt>>3)&1; for(i=0;i<5;i++) upg[i]=sv.up[i];
}
