from pathlib import Path
import hashlib,json
p=Path('vibrator_impl_reference.so'); b=p.read_bytes()
old=b'/sys/class/leds/vibrator'; new=b'/sys/class/meizu/motor'
assert b.count(old+b'\0')==1 and len(new)<=len(old)
o=b.index(old+b'\0'); out=b[:o]+new+bytes(len(old)-len(new))+b[o+len(old):]
assert len(out)==len(b)
Path('vibrator_impl_compat.so').write_bytes(out)
proof=dict(original_sha256=hashlib.sha256(b).hexdigest(),patched_sha256=hashlib.sha256(out).hexdigest(),offset=hex(o),old_path=old.decode(),new_path=new.decode(),changed_size=len(old))
Path('vibrator_compat_proof.json').write_text(json.dumps(proof,indent=2)); print(json.dumps(proof,indent=2))
