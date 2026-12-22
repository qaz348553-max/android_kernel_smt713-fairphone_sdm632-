#!/usr/bin/env python3
"""mkboot.py ORIG_boot.img Image.gz DTB_DIR OUT.img
Reuses the original ramdisk/addresses, swaps in the new kernel and a QCDT v2 table."""
import hashlib, struct, sys, zlib

orig, kern, dtbdir, out = sys.argv[1:5]
b = open(orig, 'rb').read()
ks, ka, rs, ra, ss, sa, ta, ps, dt = struct.unpack('<9I', b[8:44])
pad = lambda d: d + b'\0' * (-len(d) % ps)
al = lambda n: (n + ps - 1) // ps * ps
ramdisk = b[ps + al(ks):][:rs]
kernel = open(kern, 'rb').read()

# The 4.9 kernel (~44 MB with BSS) overruns the stock tags/ramdisk addresses,
# so LK would overwrite it with the DTB. Move both above the kernel.
ta, ra = 0x83000000, 0x83200000
image = zlib.decompress(kernel, 31)
kernel_end = 0x80080000 + struct.unpack('<Q', image[16:24])[0]
assert kernel_end <= ta, f'kernel ends at {kernel_end:#x}, overlaps tags {ta:#x}'
assert ra + len(ramdisk) <= 0x84700000, 'ramdisk hits reserved memory'

REV = {'00': 0, '01': 1, '04': 4, '05': 5}
blobs = [(v, pad(open(f'{dtbdir}/msm8976-gts28vewifi-rev{k}.dtb', 'rb').read()))
         for k, v in REV.items()]
off = al(12 + 24 * len(blobs) + 4)
table = b'QCDT' + struct.pack('<2I', 2, len(blobs))
for variant, blob in blobs:
    table += struct.pack('<6I', 0x116, 8, variant, 0x10001, off, len(blob))
    off += len(blob)
dtimg = pad(table + b'\0' * 4) + b''.join(x for _, x in blobs)

cmd = b[64:576].split(b'\0')[0].decode().split()
cmd = [c for c in cmd if not c.startswith('console=') and c not in ('earlyprintk', 'ignore_loglevel', 'panic=5')]
cmd += ['console=ttyMSM0,115200n8', 'ignore_loglevel', 'panic=5']
cmd = ' '.join(cmd).encode()
assert len(cmd) < 512

sha = hashlib.sha1()
for d in (kernel, ramdisk, b'', dtimg):
    sha.update(d)
    sha.update(struct.pack('<I', len(d)))
head = (b'ANDROID!' + struct.pack('<9I', len(kernel), ka, len(ramdisk), ra, 0, sa, ta, ps, len(dtimg))
        + b[44:64] + cmd.ljust(512, b'\0') + sha.digest().ljust(32, b'\0'))
img = pad(head) + pad(kernel) + pad(ramdisk) + pad(dtimg)
if b'SEANDROIDENFORCE' in b:
    img += b'SEANDROIDENFORCE'
open(out, 'wb').write(img)
print(out, len(img), 'bytes')
