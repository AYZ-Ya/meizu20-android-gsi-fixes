from pathlib import Path
import struct, hashlib,json
from elftools.elf.elffile import ELFFile
from capstone import Cs,CS_ARCH_ARM64,CS_MODE_ARM
b=bytearray(Path('cameraserver.original').read_bytes())
with open('cameraserver.original','rb') as f:
 e=ELFFile(f); r=e.get_section_by_name('.rela.plt'); sy=e.get_section(r['sh_link'])
 names=[sy.get_symbol(x['r_info_sym']).name for x in r.iter_relocations() if x['r_offset']==0x466470]
 assert names==['_ZN7android7IBinder28addFrozenStateChangeCallbackERKNS_2wpINS0_25FrozenStateChangeCallbackEEE']
assert struct.unpack_from('<I',b,0x120250)[0]==0x94000000+((0x429448-0x120250)//4)
md=Cs(CS_ARCH_ARM64,CS_MODE_ARM)
ins=list(md.disasm(bytes(b[0x120258:0x12025c]),0x120258))
assert len(ins)==1 and ins[0].mnemonic=='mov' and ins[0].op_str=='w27, w0'
cave=0x42ef68
assert b[cave:cave+12]==bytes(12)
def branch(src,dst): return 0x14000000|(((dst-src)//4)&0x3ffffff)
struct.pack_into('<I',b,0x120258,branch(0x120258,cave))
struct.pack_into('<III',b,cave,0x3100981f,0x1a8003fb,branch(cave+8,0x12025c))
phoff=struct.unpack_from('<Q',b,32)[0]; ents,num=struct.unpack_from('<HH',b,54)
found=0
for i in range(num):
 p=phoff+i*ents; typ,flags=struct.unpack_from('<II',b,p)
 if typ==1 and flags==5:
  fs,ms=struct.unpack_from('<QQ',b,p+32)
  assert fs==ms==0x356f68
  struct.pack_into('<QQ',b,p+32,fs+12,ms+12); found+=1
assert found==1
Path('cameraserver.compat').write_bytes(b)
proof=dict(original_sha256=hashlib.sha256(Path('cameraserver.original').read_bytes()).hexdigest(),patched_sha256=hashlib.sha256(b).hexdigest(),purpose='Only convert INVALID_OPERATION (-ENOSYS, -38) from optional addFrozenStateChangeCallback to OK. Preserve death notification and other errors.',patch_address='0x120258',trampoline_address=hex(cave))
Path('camera_compat_proof.json').write_text(json.dumps(proof,indent=2))
print(json.dumps(proof,indent=2))
for ins in md.disasm(bytes(b[cave:cave+12]),cave): print(hex(ins.address),ins.mnemonic,ins.op_str)
