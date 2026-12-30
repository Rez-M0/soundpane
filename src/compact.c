/* Soundpane 0.3.0 - compact mode, added on top of the 0.2.1 program. */
typedef unsigned char u8; typedef unsigned long long u64; typedef long long i64; typedef unsigned short wch;
typedef struct { int l,t,r,b; } RECT_; typedef struct { int x,y; } POINT_;
typedef struct { unsigned cb; RECT_ mon,work; unsigned fl; } MONINFO;
typedef struct { wch* p; u64 n; u64 b[2]; } WStr;
typedef struct { void* buf[2]; void* mgr; void* inv; } Fn;
typedef struct { int op; float a[4]; float x,y; } Cmd;            /* 28 bytes, 24x24 grid */
typedef struct { const Cmd* c; u64 n; } Glyph;

/* functions already inside Soundpane */
void  sp_paint(u8*,float); float sp_page(u8*,float,float); void sp_title(u8*,float);
void  sp_fit(u8*); void sp_card(u8*,void*,float,float); void sp_save(u8*); void sp_setpage(u8*,int);
void  sp_button(u8*,float,float,const Glyph*,float,WStr*,WStr*,float*,Fn*,int);
void  sp_wstr(WStr*,const wch*); void sp_wfree(WStr*); u8* sp_hit(u8*,float,float);
void  sp_putbool(void*,const wch*,int); u8 sp_wseq(WStr*,const wch*); u8 sp_getbool(WStr**);
i64   sp_wndproc(void*,unsigned,u64,i64); void sp_mgr(void);
/* Windows functions, through Soundpane's own import table */
extern i64  (*iGetWindowLongPtrW)(void*,int); extern int (*iScreenToClient)(void*,POINT_*);
extern int  (*iGetWindowRect)(void*,RECT_*);  extern void* (*iMonitorFromWindow)(void*,unsigned);
extern int  (*iGetMonitorInfoW)(void*,MONINFO*); extern int (*iSetWindowPos)(void*,void*,int,int,int,int,unsigned);

#define FULL_W 360.0f
#define MINI_W 280.0f
#define MINI_H 66.0f
#define P(a,o,T) (*(T*)((a)+(o)))
float g_width = FULL_W;
static u8 g_compact = 0;

static const Cmd c_fold[6]={{'M',{0},7,20},{'L',{0},12,15},{'L',{0},17,20},{'M',{0},7,4},{'L',{0},12,9},{'L',{0},17,4}};
static const Cmd c_open[6]={{'M',{0},7,15},{'L',{0},12,20},{'L',{0},17,15},{'M',{0},7,9},{'L',{0},12,4},{'L',{0},17,9}};
static const Cmd c_x[4]={{'M',{0},18,6},{'L',{0},6,18},{'M',{0},6,6},{'L',{0},18,18}};

/* one fixed address per icon: Soundpane caches shapes by address */
static Glyph g_icon[3];

static int active(u8* a){
    if(!g_compact || P(a,0x2f8,int)) return 0;
    return P(a,0x130,u8*)!=0;
}
static void toggle(u8* a){ g_compact^=1; sp_setpage(a,0); sp_save(a); }
static void inv_toggle(void** f){ toggle((u8*)*f); }
static void inv_close(void** f){ sp_wndproc(P((u8*)*f,0x100,void*),0x10,0,0); }

static void button(u8* a,float x,float y,int icon,float size,const wch* id,const wch* tip,void* inv){
    if(!g_icon[0].c){ g_icon[0].c=c_fold; g_icon[0].n=6; g_icon[1].c=c_open; g_icon[1].n=6; g_icon[2].c=c_x; g_icon[2].n=4; }
    WStr i,t; float col[4]; Fn f;
    for(int k=0;k<4;k++) col[k]=P(a,0x2b0+4*k,float);
    f.buf[0]=a; f.buf[1]=0; f.mgr=(void*)sp_mgr; f.inv=inv;
    sp_wstr(&i,id); sp_wstr(&t,tip);
    sp_button(a,x,y,&g_icon[icon],size,&i,&t,col,&f,0);
    sp_wfree(&t); sp_wfree(&i);
}

void hk_paint(u8* a,float w){ (void)w; g_width=active(a)?MINI_W:FULL_W; sp_paint(a,g_width); }

float hk_page(u8* a,float w,float y){
    if(!active(a)) return sp_page(a,w,y);
    /* the full page is clipped below the title bar; the mini card uses the whole window */
    void** rt=P(a,0x168,void**); void** vt=*(void***)rt; float clip[4]={0,0,w,MINI_H};
    ((void(*)(void*))vt[0x170/8])(rt); ((void(*)(void*,float*,int))vt[0x168/8])(rt,clip,1);
    /* forget card positions from the last full page */
    u8 *b=P(a,0x518,u8*),*e=P(a,0x520,u8*);
    for(u8* i=b;i!=e;i+=0x28) sp_wfree((WStr*)i);
    P(a,0x520,u8*)=b; P(a,0x530,float)=-1.0f;
    u8* st=P(a,0x130,u8*); u8 *o=P(st,0,u8*),*end=P(st,8,u8*),*d=o;
    for(;o!=end;o+=0xd8) if(o[0xd1]){ d=o; break; }
    P(a,0x3d4,float)=0;
    if(d!=end) sp_card(a,d,6.0f,w-27.0f);
    return MINI_H;
}

void hk_title(u8* a,float w){
    if(active(a)){
        button(a,w-18,20,1,15,L"unfold",L"Show everything",inv_toggle);
        button(a,w-18,46,2,15,L"close",L"Close to the tray",inv_close);
        return;
    }
    sp_title(a,w);
    if(!P(a,0x2f8,int)) button(a,w-129,20.5f,0,15,L"fold",L"Shrink to one small bar",inv_toggle);
}

void hk_fit(u8* a){
    void* h=P(a,0x100,void*); RECT_ r,n; MONINFO m;
    static u8 started;
    if(!started){ started=1;
        if(active(a)){ /* start at the right height, so the bar does not creep on every launch */
            iGetWindowRect(h,&r); P(a,0x3d0,float)=MINI_H;
            iSetWindowPos(h,0,0,0,r.r-r.l,(int)(MINI_H*P(a,0x128,float)/96.0f+0.5f),0x16);
        } }
    iGetWindowRect(h,&r); sp_fit(a); iGetWindowRect(h,&n);
    int ow=r.r-r.l, nw=n.r-n.l;
    if(ow==nw || a[0xa]) return;
    /* free-floating: keep whichever side is nearer the screen edge where it was */
    m.cb=sizeof m; iGetMonitorInfoW(iMonitorFromWindow(h,2),&m);
    int x=n.l;
    if(r.l-m.work.l > m.work.r-r.r) x=r.r-nw;
    if(x+nw>m.work.r) x=m.work.r-nw;
    if(x<m.work.l) x=m.work.l;
    if(x!=n.l) iSetWindowPos(h,0,x,n.t,0,0,0x15);
    P(a,0x14,int)=x; P(a,0x18,int)=n.t; sp_save(a);
}

i64 hk_wndproc(void* h,unsigned msg,u64 wp,i64 lp){
    if(msg==0x84||msg==0xA3){
        u8* a=(u8*)iGetWindowLongPtrW(h,-21);
        if(a && msg==0xA3 && wp==2 && !P(a,0x2f8,int)){ toggle(a); return 0; }
        if(a && msg==0x84 && active(a)){
            POINT_ p; p.x=(short)lp; p.y=(short)(lp>>16); iScreenToClient(h,&p);
            float k=96.0f/P(a,0x128,float); u8* t=sp_hit(a,p.x*k,p.y*k);
            if(!t) return 2;
            wch* s=P(t,0x10,wch*); u64 n=P(t,0x18,u64);
            return (n>=5&&s[0]=='c'&&s[1]=='a'&&s[2]=='r'&&s[3]=='d'&&s[4]=='|')?2:1;
        }
    }
    return sp_wndproc(h,msg,wp,lp);
}

/* settings.txt: one extra line, "compact" */
void hk_putcorner(void* ctx,const wch* key,int v){ sp_putbool(ctx,key,v); sp_putbool(ctx,L"compact",g_compact); }
u8 hk_key_c(WStr* key,const wch* want,WStr** vec){
    if(vec[1]-vec[0]>=2 && sp_wseq(key,L"compact")){ g_compact=sp_getbool(vec); g_width=g_compact?MINI_W:FULL_W; }
    return sp_wseq(key,want);
}
__asm__(".globl hk_key\nhk_key:\n lea 0xa8(%rsp),%r8\n jmp hk_key_c\n");
