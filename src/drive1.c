/* player 2's copy of the driving code; lives in the menu bank, which has room */
#include "mr.h"
extern u16 ppos[2],pspd16[2],pfuel[2],plast[2]; extern s16 px[2]; extern u8 plap[2],pnit[2],ptok[2],pturbo[2],pdone[2],prank[2],pskid[2],psteer[2];
extern u16 pstep,fdist[2],ptop[2],fuelrate,clockt,tsec; extern u8 pprev[2],pacc[2],pgrip[2],pfr[2],pnlen[2],opt_auto,slip,tsub,flick,draft,pcan[2],pspin[2],pair[2],gear[2],pseg[2],ck_,airt,mercy[2],opt_man,hs[2],gst,gfc,rules,demo,carsel[2];
extern s16 gap,mtnacc[2]; extern s8 pst[2]; extern const u16 gtop_[6];
#define gtop gtop_
#define trial_skip(k) 0
void crash1(u8 v,u16 to); void stand1(void); u8 edgeof1(u8 s);
#define crash crash1
#define stand stand1
static const u8 kerb[4]={134,84,158,134};
#define edgeof(s) kerb[twid[s]&3]
#define v 1
#define DRIVE x_drive1
#define OWN x_own1
#include "drive.h"
