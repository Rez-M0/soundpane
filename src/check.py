"""Checks an .exe against the strict layout rules the Windows loader applies (Wine skips several)."""
import pefile,sys,struct
def check(f):
    pe=pefile.PE(f); o=pe.OPTIONAL_HEADER; size=len(open(f,'rb').read()); e=[]
    up=lambda v,a:(v+a-1)//a*a
    nxt=up(o.SizeOfHeaders,o.SectionAlignment)
    hdr=pe.sections[0].get_file_offset()+40*len(pe.sections)
    if hdr>o.SizeOfHeaders: e.append('section table overruns headers')
    rawend=o.SizeOfHeaders
    for s in pe.sections:
        n=s.Name.rstrip(b'\0').decode()
        if s.VirtualAddress!=nxt: e.append(f'{n}: starts at {s.VirtualAddress:#x}, Windows needs {nxt:#x}')
        vs=s.Misc_VirtualSize or s.SizeOfRawData
        if not vs: e.append(n+': empty')
        nxt=s.VirtualAddress+up(vs,o.SectionAlignment)
        if s.SizeOfRawData:
            if s.PointerToRawData%o.FileAlignment or s.SizeOfRawData%o.FileAlignment: e.append(n+': raw misaligned')
            if s.PointerToRawData<rawend: e.append(n+': raw overlap')
            rawend=s.PointerToRawData+s.SizeOfRawData
            if rawend>size: e.append(n+': runs past end of file')
        c=s.Characteristics
        if c&0x20000000 and c&0x80000000: e.append(n+': writable+executable')
    if o.SizeOfImage!=nxt: e.append(f'SizeOfImage {o.SizeOfImage:#x}, needs {nxt:#x}')
    if not pe.verify_checksum(): e.append('checksum')
    m=pe.get_memory_mapped_image()
    for i,d in enumerate(o.DATA_DIRECTORY):
        if i!=4 and d.Size and not any(s.VirtualAddress<=d.VirtualAddress and d.VirtualAddress+d.Size<=s.VirtualAddress+up(max(s.Misc_VirtualSize,1),4096) for s in pe.sections): e.append(f'directory {i} outside sections')
    x=o.DATA_DIRECTORY[3]; last=0
    for k in range(x.VirtualAddress,x.VirtualAddress+x.Size,12):
        a,b,u=struct.unpack_from('<III',m,k)
        if not(last<=a<b) or m[u]&7 not in(1,2): e.append(f'unwind entry {a:#x} bad'); break
        last=b
    print(f, 'PASS' if not e else 'FAIL'); [print('   ',i) for i in e]; return not e
if __name__=='__main__': sys.exit(not all([check(f) for f in sys.argv[1:]]))
