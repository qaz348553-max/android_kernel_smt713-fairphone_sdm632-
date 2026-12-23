#!/usr/bin/env python3
"""v25_patch.py IN_boot.img OUT_boot.img   (or: v25_patch.py --dtb FILE...)
pm8004_s5 regulator-max-microvolt -> 1180000 (boot voltage), edited in place."""
import hashlib, struct, sys

def fix(d, base):
    _, total, os_, strs = struct.unpack_from('>4I', d, base)
    p, st, n_fixed = base + os_, [], 0
    while True:
        t = struct.unpack_from('>I', d, p)[0]; p += 4
        if t == 1:
            e = d.index(0, p); st.append(bytes(d[p:e])); p = base + ((e - base + 4) & ~3)
        elif t == 2: st.pop()
        elif t == 3:
            n, no = struct.unpack_from('>2I', d, p); a = base + strs + no
            name = bytes(d[a:d.index(0, a)])
            if (name == b'regulator-max-microvolt' and len(st) > 1
                    and st[-1] == b'qpnp-regulator@2000' and st[-2] == b'qcom,pm8004@5'):
                old = struct.unpack_from('>I', d, p + 8)[0]
                struct.pack_into('>I', d, p + 8, 1180000); n_fixed += 1
                print('  pm8004_s5 max', old, '-> 1180000')
            p += 8 + ((n + 3) & ~3)
        elif t == 9: return n_fixed
        elif t != 4: raise ValueError(f'bad FDT tag {t}')

if sys.argv[1] == '--dtb':
    for f in sys.argv[2:]:
        d = bytearray(open(f, 'rb').read())
        assert fix(d, 0) == 1, f
        open(f, 'wb').write(d)
    sys.exit()

src = open(sys.argv[1], 'rb').read(); d = bytearray(src)
i = count = 0
while (i := d.find(b'\xd0\x0d\xfe\xed', i)) >= 0:
    size = struct.unpack_from('>I', d, i + 4)[0]
    if 100000 < size < 2000000:
        count += fix(d, i); i += size
    else:
        i += 4
assert count == 4, f'expected 4 DTBs, patched {count}'

ks, _, rs, _, ss, _, _, ps, dts = struct.unpack_from('<9I', d, 8)
def img_id(buf, with_dt):
    h, o = hashlib.sha1(), ps
    for z in (ks, rs, ss) + ((dts,) if with_dt else ()):
        h.update(buf[o:o + z]); h.update(struct.pack('<I', z)); o += (z + ps - 1) // ps * ps
    return h.digest()
for w in (False, True):
    if img_id(src, w) == src[576:596]:
        d[576:596] = img_id(d, w); break
open(sys.argv[2], 'wb').write(d)
print(sys.argv[2], len(d), 'md5', hashlib.md5(d).hexdigest())
