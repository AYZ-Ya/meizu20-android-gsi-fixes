import struct, hashlib, json
from pathlib import Path
b=bytearray(Path('netd.original.o').read_bytes())
shoff=struct.unpack_from('<Q',b,40)[0]; size,num,st=struct.unpack_from('<HHH',b,58)
secs=[struct.unpack_from('<IIQQQQIIQQ',b,shoff+i*size) for i in range(num)]
names=b[secs[st][4]:secs[st][4]+secs[st][5]]
def decoded(code,i):
 op,rr,off,imm=struct.unpack_from('<BBhi',code,i*8)
 return op,rr&15,rr>>4,off,imm

def dead_until_exit(code,start,reg):
 n=len(code)//8; visited=set(); pending=[start]
 while pending:
  i=pending.pop()
  if i in visited: continue
  if not 0<=i<n: raise RuntimeError('invalid control flow')
  visited.add(i)
  op,d,s,off,imm=decoded(code,i); cl=op&7; alu=op&0xf0; x=bool(op&8)
  reads=set(); writes=set(); succ=[i+1]
  if op==0x18: writes={d}; succ=[i+2]
  elif cl==1: reads={s}; writes={d}
  elif cl==2: reads={d}
  elif cl==3:
   reads={d,s}
   if op&0xe0==0xc0 and imm&1: writes={s}
  elif cl in (4,7):
   writes={d}
   if alu!=0xb0: reads.add(d)
   if x and alu not in (0x80,0xd0): reads.add(s)
  elif cl in (5,6):
   if alu==0x90: reads={0}; succ=[]
   elif alu==0x80: reads=set(range(1,6)); writes=set(range(6))
   elif alu==0: succ=[i+1+off]
   else:
    reads={d}
    if x: reads.add(s)
    succ=[i+1,i+1+off]
  else: raise RuntimeError('unknown opcode '+hex(op))
  if reg in reads: return False, sorted(visited)
  if reg not in writes: pending.extend(succ)
 return True,sorted(visited)

changes=[]
for sh in secs:
 name=names[sh[0]:].split(b'\0')[0].decode()
 if not sh[2]&4 or not sh[5]: continue
 code=bytes(b[sh[4]:sh[4]+sh[5]])
 for i in range(len(code)//8):
  op,d,s,off,imm=decoded(code,i)
  if op in (0xc3,0xdb) and imm:
   if imm!=1 or not name.startswith('egress/stats$'): raise RuntimeError('Unexpected atomic')
   safe,path=dead_until_exit(code,i+1,s)
   if not safe: raise RuntimeError('Fetch result is live: '+name+' '+str(i))
   struct.pack_into('<i',b,sh[4]+i*8+4,0)
   changes.append(dict(section=name,instruction=i,source_register=s,checked_instructions=path))
assert len(changes)==14
Path('netd.compat.o').write_bytes(b)
Path('netd_compat_proof.json').write_text(json.dumps(dict(original_sha256=hashlib.sha256(Path('netd.original.o').read_bytes()).hexdigest(),patched_sha256=hashlib.sha256(b).hexdigest(),changes=changes),indent=2))
for c in changes: print(c['section'],c['instruction'],'fetch result unused; checked',c['checked_instructions'])
print('patched_sha256',hashlib.sha256(b).hexdigest())
