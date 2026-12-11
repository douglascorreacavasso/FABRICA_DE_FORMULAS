from pathlib import Path
import struct,subprocess,tempfile
root=Path(__file__).resolve().parents[2]
raw=(root/'assets/icone.ico').read_bytes();_,typ,n=struct.unpack_from('<HHH',raw)
entries=[]
for i in range(n):
 w,h,c,r,planes,bits,size,offset=struct.unpack_from('<BBBBHHII',raw,6+16*i)
 entries.append((struct.pack('<BBBBHHIH',w,h,c,r,planes,bits,size,i+1),raw[offset:offset+size]))
group=struct.pack('<HHH',0,1,n)+b''.join(e[0] for e in entries)
lines=['.section .rsrc$01,"dr"','.balign 4','root:','.long 0,0','.short 0,0,0,2','.long 3, icons-root+0x80000000','.long 14, groups-root+0x80000000','icons:','.long 0,0',f'.short 0,0,0,{n}']
for i in range(n):lines.append(f'.long {i+1},lang{i}-root+0x80000000')
lines+=['groups:','.long 0,0','.short 0,0,0,1','.long 1,langgroup-root+0x80000000']
for i in range(n):lines += [f'lang{i}:','.long 0,0','.short 0,0,0,1',f'.long 1033,entry{i}-root']
lines+=['langgroup:','.long 0,0','.short 0,0,0,1','.long 1033,entrygroup-root']
for i,(_,data) in enumerate(entries):lines += [f'entry{i}:',f'.long data{i}@IMGREL,{len(data)},0,0']
lines += ['entrygroup:',f'.long datagroup@IMGREL,{len(group)},0,0','.section .rsrc$02,"dr"','.balign 4']
for i,(_,data) in enumerate(entries):lines += [f'data{i}:']+['.byte '+','.join(str(x) for x in data[j:j+64]) for j in range(0,len(data),64)]+['.balign 4']
lines += ['datagroup:','.byte '+','.join(str(x) for x in group),'.balign 4']
with tempfile.TemporaryDirectory() as td:
 asm=Path(td)/'icon.s';asm.write_text('\n'.join(lines)+'\n'); subprocess.run(['clang','--target=x86_64-w64-windows-gnu','-c',str(asm),'-o',str(root/'instalador/bootstrap/icone_windows_amd64.syso')],check=True)
