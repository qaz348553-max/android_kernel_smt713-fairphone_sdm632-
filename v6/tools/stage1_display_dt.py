#!/usr/bin/env python3
"""v13 화면 1단계 DTB 수정 (바이너리 트리 편집, 속성 값은 바이트 그대로 보존).
  1) /soc.0/qcom,iommu@1e00000 (apps_iommu)를 3.10 msm_iommu 형식 -> 4.9 arm-smmu(qcom,smmu-v2)로 변환
  2) /soc.0/qcom,gcc-mdss@1800000 활성화 (부모 DSI PLL이 없어 2단계까지 probe defer 예상)
사용: python3 stage1_display_dt.py in.dtb [out.dtb]   (out 생략 시 in을 덮어씀)"""
import struct, sys

class N:
    def __init__(s, name): s.name, s.props, s.kids = name, [], []
    def get(s, k):
        for p in s.props:
            if p[0] == k: return p[1]
    def set(s, k, v):
        for p in s.props:
            if p[0] == k: p[1] = v; return
        s.props.append([k, v])
    def delete(s, *ks): s.props = [p for p in s.props if p[0] not in ks]
    def kid(s, n):
        for c in s.kids:
            if c.name == n: return c
        raise KeyError(n)

def parse(b):
    (magic, tot, off_s, off_str, off_rsv, ver, lc, bcpu, sz_str, sz_s) = struct.unpack('>10I', b[:40])
    assert magic == 0xd00dfeed
    strs = b[off_str:off_str + sz_str]
    rsv = b[off_rsv:off_s]
    p, st, root, stack = off_s, 0, None, []
    while True:
        t = struct.unpack('>I', b[p:p+4])[0]; p += 4
        if t == 1:
            e = b.index(b'\0', p); n = N(b[p:e].decode()); p = (e + 4) & ~3
            if stack: stack[-1].kids.append(n)
            else: root = n
            stack.append(n)
        elif t == 2: stack.pop()
        elif t == 3:
            ln, no = struct.unpack('>2I', b[p:p+8]); p += 8
            nm = strs[no:strs.index(b'\0', no)].decode()
            stack[-1].props.append([nm, b[p:p+ln]]); p = (p + ln + 3) & ~3
        elif t == 4: pass
        elif t == 9: break
    return root, rsv, ver, lc, bcpu

def build(root, rsv, ver, lc, bcpu):
    strs, soff, out = bytearray(), {}, bytearray()
    def w(n):
        out.extend(struct.pack('>I', 1)); out.extend(n.name.encode() + b'\0')
        while len(out) % 4: out.append(0)
        for k, v in n.props:
            if k not in soff: soff[k] = len(strs); strs.extend(k.encode() + b'\0')
            out.extend(struct.pack('>3I', 3, len(v), soff[k])); out.extend(v)
            while len(out) % 4: out.append(0)
        for c in n.kids: w(c)
        out.extend(struct.pack('>I', 2))
    w(root); out.extend(struct.pack('>I', 9))
    off_rsv = 40; off_s = off_rsv + len(rsv); off_str = off_s + len(out)
    tot = off_str + len(strs)
    hdr = struct.pack('>10I', 0xd00dfeed, tot, off_s, off_str, off_rsv, ver, lc, bcpu, len(strs), len(out))
    return hdr + rsv + bytes(out) + bytes(strs)

def cells(*v): return b''.join(struct.pack('>I', x) for x in v)
def s(x): return x.encode() + b'\0'

# 스톡 ctx 노드에서 확인된 CB0..CB28 IRQ(SPI) + 8953 패턴으로 추정한 CB13/14/29/30, CB31은 임의 채움
CB_IRQS = [0xfe, 0xff, 0x35, 0x36, 0x3a, 0x3c, 0x3d, 0x4c, 0x4d, 0x50, 0x5e, 0x65, 0x66,
           0x67, 0x68, 0x69, 0x6a, 0x6d, 0x6e, 0x6f, 0x70, 0x71, 0x72, 0x73, 0x74, 0x75,
           0x76, 0x77, 0x78, 0x79, 0x7a, 0xfd]

def stage1(root):
    soc = root.kid('soc.0')
    m = soc.kid('qcom,iommu@1e00000')
    assert m.get('compatible').startswith(b'qcom,msm-smmu-v2'), 'already converted?'
    m.kids = []                                   # 3.10 qcom,iommu-ctx@* 삭제
    m.delete('interrupt-names', 'qcom,cb-base-offset', 'qcom,iommu-secure-id', 'label', 'reg-names')
    m.set('compatible', s('qcom,smmu-v2'))
    m.set('qcom,tz-device-id', s('APPS'))         # 0x11 = TZ_DEVICE_APPS (스톡 secure-id와 일치)
    m.set('#iommu-cells', cells(2))
    m.set('#global-interrupts', cells(0))
    for f in ('qcom,skip-init', 'qcom,enable-static-cb', 'qcom,use-3-lvl-tables', 'qcom,disable-atos'): m.set(f, b'')
    m.set('interrupts', b''.join(cells(0, i, 4) for i in CB_IRQS))
    m.set('status', s('okay'))
    soc.kid('qcom,gcc-mdss@1800000').set('status', s('okay'))

if __name__ == '__main__':
    src = sys.argv[1]; dst = sys.argv[2] if len(sys.argv) > 2 else src
    root, rsv, ver, lc, bcpu = parse(open(src, 'rb').read())
    stage1(root)
    open(dst, 'wb').write(build(root, rsv, ver, lc, bcpu))
