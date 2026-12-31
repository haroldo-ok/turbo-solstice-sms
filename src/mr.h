#ifndef MR_H
#define MR_H
#include "data.h"
typedef unsigned char u8; typedef signed char s8; typedef unsigned int u16; typedef int s16; typedef unsigned long u32;
__sfr __at 0xbe VDPD; __sfr __at 0xbf VDPC; __sfr __at 0x7e VCNT; __sfr __at 0x7f PSG; __sfr __at 0xdc JOYA; __sfr __at 0xdd JOYB;
volatile __at 0xffff u8 BANK2; volatile __at 0xfffc u8 SRAMC;
#define DI __asm__("di")
#define EI __asm__("ei")
/* page aligned work tables, see engine.c */
__at 0xc000 s8 T_CURVE[256];
__at 0xc100 s8 T_LAT[256];
__at 0xc200 u8 T_YO[256];
__at 0xc300 u8 T_DL[256];
__at 0xc400 u8 T_SCR[512];
__at 0xc600 u8 satY[64];
__at 0xc640 u8 satX[128];
__at 0xd700 u8 T_SAT2[256];      /* second sprite list, same layout as satY/satX */
__at 0xd800 u8 T_SCR3[256];      /* third scroll table */
__at 0xd900 u8 ghost[256];       /* ghost being chased */
__at 0xdc00 u8 T_NAME[512];      /* road tile rows unpacked for the upload job */
__at 0xda00 u8 zd_near[256];     /* distance -> perspective index, copied from ROM */
__at 0xdb00 u8 zd_far[256];
/* ---- engine ---- */
extern volatile u8 nmi_flag, frames, ready, want[2], cur[2];
extern volatile u16 acc[2]; extern volatile u16 spd[2];
extern u8 nviews, stripes[48]; extern u8 sn; extern u8 hud[2][32]; extern volatile u8 huddirty;
extern u8 *back; extern u8 region[2]; extern u8 mtn[2];
extern u8 musbank_on;
extern volatile u16 tk; extern u8 pal50, satpg; void detect_pal(void); void publish(void); void want_pose(u8 v,u8 p); void sprites_begin(void);
extern volatile u8 eng_on, eng_vol; extern volatile u16 eng_per; u8 sfx_busy(void); extern u8 opt_eng, opt_man;
void tunnel_light(void); extern u8 onc_slot;
#define P_NARROW 61
#define P_WIDE 62
#define P_TAPER 63
void wait_frame(void);
void vaddr(u16 a); void vset(u16 a,u8 v,u16 n); void vcopy(const u8*s,u16 a,u16 n);
void copyb(u8 *d,const u8 *s,u16 n);
void screen_off(void); void screen_on(void); void vreg(u16 r);
typedef struct{ char name[14]; u8 wx,surf,obs,pad_; u8 cv[13],base; }stage; extern stage stg; void stage_info(u8 n); void set_light(u8 step);
#define STAGE() ((crs.v[C_THEME]<<2)|crs.v[C_VAR])
extern u8 slot_t[4][4],slot_c[4][4],nslots,ryaw; void rival_yaw(void);
void race_video(u8 st,u8 c0,u8 c1); void race_video_on(void); void race_video_off(void);
void build_view(u8 v,u8 seg_c0,u8 delta_row,u8 z0,u8 latrow);
void set_car_pose(u8 v,u8 car,u8 pose);
void spr(s16 x,s16 y,u8 tile,u8 cr);
u8 pad(u8 p); extern s8 pj_x; extern u8 pj_v,pj_r,pz_y,pz_i; extern s16 pz_x; u8 project(u16 z); void put(u8 tile,u8 cr); u16 mul8(u8 a,u8 b);
u16 rnd(void); void srnd(u16 s); extern u16 seed;
void play_song(u8 n); void play_sfx(u8 n); void music_tick(void); void psg_quiet(void);
extern u8 opt_music;
/* ---- track ---- */
enum{C_TYPE,C_THEME,C_CURVES,C_SHARP,C_LEN,C_HILLS,C_STEEP,C_SCENE,C_SCATTER,C_OBST,C_DIFF,C_SEED,C_VAR,C_N};
typedef struct{u8 v[C_N];}course;
extern course crs; extern const u8 cmax[C_N];
extern s8 tcurve[128]; extern u8 thill[128],titem[128],tscen[256]; extern u8 tlen,tlaps,twid[128]; extern u8 toktot;
#define TW_TUN 4
#define TW_GAN 8
#define TW_AVE 16
#define TW_POR 32
#define TW_DIV 64
#define TW_LMK 128
extern u8 opt_steer,opt_diff,hzk,lmk,gust,shake,nflash; extern s16 hz_z,hz_x,hz_h; void hazards(u8 n,u16 d); void view_reset(void); void draw_extra(u8 v); void draw_debris(u8 v,u8 x,u8 y);
void track_build(void); void course_encode(u8*s); u8 course_decode(const u8*s);
void course_pack(u8*b); void course_unpack(const u8*b); void course_preset(u8 list,u8 i);
/* ---- race ---- */
typedef struct{u8 pos,retired,tokens,fuel; u16 time; u16 points;}result; extern u8 drv[5]; extern u8 grudge[5],boss,duel,mirror,hit_,pcrash[2],opt_rule; void hs_(u8 r,u8 x,u8 t); void hud_draw(u8 v); u8 autopilot(u8 v); void minds(u8 n,u16 d); void bump(u8 n); void ceiling(u8 on); extern u8 trial,ghost_ok; extern u16 ghost_n; extern u8 grec[240];
extern result res[2]; extern u8 players,rules,demo,gst,carsel[2]; 
void race(void); void race_main(void); void ui_main(void); volatile __at 0xfffe u8 BANK1;
extern const u8 car_stat[10][5]; extern u8 upg[5];
/* ---- menus / save ---- */
typedef struct{u8 magic[4]; u8 up[5]; u8 cupdone[8]; u16 best[32]; u16 total; u16 purse; u16 btime[32]; u8 endur; u8 lst[9][5]; u8 lstn; u8 opt; u8 sum; /* added later: */ u8 boss,mcup[8],goal[32],gift,sum2;}save;
extern save sv;
void menus(void); void put2(u8*d,u8 v); void putn(u8*d,u16 v); void puttime(u8*d,u16 t);
void ptext(u8 x,u8 y,const char*s); void hudtext(u8 r,u8 x,const char*s);
#endif
