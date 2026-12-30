import subprocess,struct,pefile,sys
SRC,OUT='../base/Soundpane-0.2.1.exe','../dist/Soundpane.exe'
B=0x140000000; NEW=0xE2000
fn=dict(sp_paint=0x140027a30,sp_page=0x140025f20,sp_title=0x1400171a0,sp_fit=0x140007af0,sp_card=0x140021d80,
 sp_save=0x14000c410,sp_setpage=0x140009460,sp_button=0x140016cd0,sp_wstr=0x140012450,sp_wfree=0x1400863b0,
 sp_hit=0x140008070,sp_putbool=0x140040a20,sp_wseq=0x140091500,sp_getbool=0x14003d950,sp_wndproc=0x1400115b0,sp_mgr=0x140011c00)
pe=pefile.PE(SRC)
imp={i.name.decode():i.address for d in pe.DIRECTORY_ENTRY_IMPORT for i in d.imports if i.name}
for n in('GetWindowLongPtrW','ScreenToClient','GetWindowRect','MonitorFromWindow','GetMonitorInfoW','SetWindowPos'): fn['i'+n]=imp[n]
G='x86_64-w64-mingw32-'
subprocess.check_call([G+'gcc','-O2','-Wall','-mcmodel=small','-ffreestanding','-fno-builtin','-fno-ident','-mno-stack-arg-probe','-fshort-wchar','-c','compact.c','-o','compact.o'])
open('l.ld','w').write('SECTIONS{ .text 0x%x : {*(.text*) . = ALIGN(16); *(.rdata*) } .data 0x%x : {*(.data*) *(.bss*) *(COMMON)} .pdata 0x%x : {*(.pdata*)} .xdata 0x%x : {*(.xdata*)} }'%(B+NEW,B+NEW+0x1000,B+NEW+0x10000,B+NEW+0x2000))
subprocess.check_call([G+'ld','-T','l.ld','--image-base',hex(B),'-e','hk_wndproc','--disable-dynamicbase','-o','c.exe','compact.o']+[f'--defsym={k}={v:#x}' for k,v in fn.items()])
c=pefile.PE('c.exe'); S={s.Name.rstrip(b'\0').decode():s for s in c.sections}
sec=lambda n:(S[n].get_data()[:S[n].Misc_VirtualSize]) if n in S else b''
sym={l.split()[2]:int(l.split()[0],16) for l in subprocess.check_output([G+'nm','c.exe'],text=True).splitlines() if len(l.split())==3}
rel=subprocess.check_output([G+'objdump','-r','compact.o'],text=True); assert 'ADDR64' not in rel, 'absolute address'
d=bytearray(open(SRC,'rb').read()); off=lambda va:pe.get_offset_from_rva(va-B)
def call(va,old,new):
    o=off(va); assert d[o]==0xE8 and va+5+struct.unpack_from('<i',d,o+1)[0]==fn[old],hex(va)
    struct.pack_into('<i',d,o+1,sym[new]-va-5)
def rip(va,n,old,new):
    o=off(va); assert va+n+struct.unpack_from('<i',d,o+n-4)[0]==old,hex(va)
    struct.pack_into('<i',d,o+n-4,new-va-n)
call(0x14000958b,'sp_paint','hk_paint'); call(0x140027ee8,'sp_page','hk_page'); call(0x140027c53,'sp_title','hk_title')
call(0x1400095ec,'sp_fit','hk_fit'); call(0x140042543,'sp_putbool','hk_putcorner'); call(0x1400487cd,'sp_wseq','hk_key')
rip(0x140008c35,7,fn['sp_wndproc'],sym['hk_wndproc'])
for va,n in((0x1400078f2,9),(0x140007ab0,8),(0x140007d03,8),(0x140009580,8)): rip(va,n,0x1400959b4,sym['g_width'])
# version 0.2.1 -> 0.3.0
a,b='0.2.1'.encode('utf-16le'),'0.3.0'.encode('utf-16le'); print('version strings',d.count(a)); d=bytearray(bytes(d).replace(a,b).replace(b'version="0.2.1.0"',b'version="0.3.0.0"'))
i=d.find(struct.pack('<I',0xFEEF04BD)); assert i>0 and struct.unpack_from('<4I',d,i+8)==(2,0x10000,2,0x10000); struct.pack_into('<4I',d,i+8,3,0,3,0)
# new sections; unwind table = original + ours
exc=pe.OPTIONAL_HEADER.DATA_DIRECTORY[3]; old=pe.get_data(exc.VirtualAddress,exc.Size)
while old[-12:]==b'\0'*12: old=old[:-12]
add=sec('.pdata')
while add[-12:]==b'\0'*12: add=add[:-12]
xd=sec('.xdata'); pd=old+add; tbl=NEW+0x3000
secs=[(b'.compact',NEW,sec('.text'),0x60000020),(b'.cdata',NEW+0x1000,sec('.data').ljust(16,b'\0'),0xC0000040),
      (b'.cxdata',NEW+0x2000,xd,0x40000040),(b'.pdata2',tbl,pd,0x40000040)]
assert all(0<len(x[2])<=0x1000 for x in secs[:3])  # sections must be contiguous for Windows
h=pe.sections[0].get_file_offset()+40*len(pe.sections); assert h+160<=0x400 and not any(d[h:h+160])
while len(d)%0x200: d.append(0)
for k,(n,va,data,ch) in enumerate(secs):
    raw=data+b'\0'*(-len(data)%0x200)
    d[h+40*k:h+40*k+40]=struct.pack('<8sIIIIIIHHI',n,len(data),va,len(raw),len(d),0,0,0,0,ch); d+=raw
fh=pe.FILE_HEADER.get_file_offset(); struct.pack_into('<H',d,fh+2,len(pe.sections)+4)
import calendar; struct.pack_into('<I',d,fh+4,calendar.timegm((2026,12,30,0,0,0)))
oh=pe.OPTIONAL_HEADER.get_file_offset(); struct.pack_into('<I',d,oh+56,(tbl+len(pd)+0xfff)&~0xfff); struct.pack_into('<II',d,exc.get_file_offset(),tbl,len(pd))
q=pefile.PE(data=bytes(d)); struct.pack_into('<I',d,oh+64,q.generate_checksum()); open(OUT,'wb').write(d)
q=pefile.PE(OUT); print('ok',len(d),'checksum',q.verify_checksum(),'warnings',q.get_warnings(),'code',len(sec('.text')),'unwind +',len(add)//12)
import check; assert check.check(OUT)
