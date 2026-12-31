/* tiny libretro front end: runs a script on Genesis Plus GX. usage: gp core rom script  ; lines: h BTNS(hex p1) BTNS(p2) | r N | s file | seq prefix n every */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <dlfcn.h>
#include "../../gpgx/libretro/libretro-common/include/libretro.h"
static unsigned short fb[720*576]; static unsigned W,Ht; static int btn[2]; static FILE*wav; static int fmt=0; static short *ab; static size_t an,ac;
static void lg(enum retro_log_level l,const char*f,...){}
static bool env(unsigned c,void*d){ switch(c){ case RETRO_ENVIRONMENT_SET_PIXEL_FORMAT: fmt=*(int*)d; return fmt==2; case RETRO_ENVIRONMENT_GET_VARIABLE: { struct retro_variable*q=d; if(getenv("GP_PAL")&&strstr(q->key,"region_detect")){ q->value="pal"; return true; } q->value=0; return false; } case RETRO_ENVIRONMENT_GET_SYSTEM_DIRECTORY: case RETRO_ENVIRONMENT_GET_SAVE_DIRECTORY: *(const char**)d="."; return true; case RETRO_ENVIRONMENT_GET_LOG_INTERFACE: ((struct retro_log_callback*)d)->log=lg; return true; } return false; }
static void vid(const void*d,unsigned w,unsigned h,size_t p){ if(!d) return; W=w;Ht=h; for(unsigned y=0;y<h;y++) memcpy(fb+y*w,(const char*)d+y*p,w*2); }
static void aud1(int16_t l,int16_t r){}
static size_t aud(const int16_t*d,size_t n){ if(an+n>ac){ ac=(an+n)*2; ab=realloc(ab,ac*2);} for(size_t i=0;i<n;i++) ab[an++]=d[i*2]; return n; }
static void poll_(void){}
static int16_t inp(unsigned p,unsigned dev,unsigned i,unsigned id){ if(p>1) return 0; if(id==RETRO_DEVICE_ID_JOYPAD_MASK) return btn[p]; return (btn[p]>>id)&1; }
static void shot(const char*f){ FILE*o=fopen(f,"wb"); fprintf(o,"P6 %u %u 255\n",W,Ht); for(unsigned i=0;i<W*Ht;i++){ unsigned v=fb[i]; unsigned char c[3]={(v>>11)*255/31,((v>>5)&63)*255/63,(v&31)*255/31}; fwrite(c,1,3,o);} fclose(o); }
static int map(const char*s){ int b=0; for(;*s;s++) switch(*s){ case 'u':b|=1<<4;break; case 'd':b|=1<<5;break; case 'l':b|=1<<6;break; case 'r':b|=1<<7;break; case '1':b|=1<<0;break; case '2':b|=1<<8;break; case 'p':b|=1<<3;break; } return b; }
int main(int c,char**v){ void*h=dlopen(v[1],RTLD_NOW); if(!h){puts(dlerror());return 1;}
#define S(n) typeof(&n) p_##n=dlsym(h,#n)
 S(retro_set_environment);S(retro_set_video_refresh);S(retro_set_audio_sample);S(retro_set_audio_sample_batch);S(retro_set_input_poll);S(retro_set_input_state);S(retro_init);S(retro_load_game);S(retro_run);
 p_retro_set_environment(env);p_retro_set_video_refresh(vid);p_retro_set_audio_sample(aud1);p_retro_set_audio_sample_batch(aud);p_retro_set_input_poll(poll_);p_retro_set_input_state(inp);p_retro_init();
 struct retro_game_info g={v[2]}; FILE*f=fopen(v[2],"rb"); fseek(f,0,2); g.size=ftell(f); rewind(f); void*b=malloc(g.size); fread(b,1,g.size,f); g.data=b; if(!p_retro_load_game(&g)){puts("load fail");return 1;}
 FILE*s=fopen(v[3],"r"); char l[256],a[200],q[200]; int n,m; while(fgets(l,256,s)){ if(l[0]=='h'){ a[0]=q[0]=0; sscanf(l+1,"%s %s",a,q); btn[0]=map(a); btn[1]=map(q); } else if(l[0]=='r'){ n=atoi(l+1); while(n--) p_retro_run(); } else if(l[0]=='t'){ sscanf(l+1,"%s",a); btn[0]=map(a); for(n=0;n<3;n++)p_retro_run(); btn[0]=0; for(n=0;n<12;n++)p_retro_run(); } else if(l[0]=='s'){ sscanf(l+1,"%s",a); shot(a); } else if(l[0]=='q'){ sscanf(l+1,"%s %d %d",a,&n,&m); for(int i=0;i<n;i++){ for(int k=0;k<m;k++)p_retro_run(); sprintf(q,"%s%03d.ppm",a,i); shot(q);} } else if(l[0]=='w'){ sscanf(l+1,"%s",a); FILE*o=fopen(a,"wb"); fwrite(ab,2,an,o); fclose(o); printf("audio %zu\n",an); } }
 return 0; }
