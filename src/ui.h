#ifndef UI_H
#define UI_H
extern u16 tbase; extern u8 k,kp,km,mx,smenu,opt_auto; extern char nb[8];
#define HI 0x0800
#define PAUSE_ __asm__("nop\nnop\nnop\nnop")
#define SRAM ((volatile u8*)0x8000)
void txt(u8 x,u8 y,const char*s,u16 attr); void ctext(u8 y,const char*s,u16 a); void cell(u8 x,u8 y,u8 t); void num(u8 x,u8 y,u16 v,u8 w,u16 a);
void timetxt(u8 x,u8 y,u16 t,u16 a); void meter(u8 x,u8 y,u8 n,u8 v); u8 key(void); void menu_song(void); void page(const char*title); void show(void);
void picture(u8 n,const char*title); void sprite16(u8 x,u8 y,u8 t); u8 vmenu_(u8 y,u8 n,const char**it,u8 sel,u8 dy);
#define vmenu(y,n,it,s,d) vmenu_(y,n,(const char**)(it),s,d)
extern const char* const cars[10]; void sv_store(void); void sv_load(void);
u8 garage(u8 p); void intro(const char*n,u8 k); void run(void); void forge(void); void lists(void); void options(void); void howto(void); void trophies(void); void at(u8 x,u8 y); void ptext(u8 x,u8 y,const char*s); void ending(void);
#endif
