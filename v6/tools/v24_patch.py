import struct,hashlib,fdt
d=bytearray(open('/mnt/user-data/uploads/t713_v23_boot.img','rb').read())
def patch(off):
    size,os_,strs=struct.unpack_from('>3I',d,off+4)
    p=off+os_; stack=[]; done=[]
    while True:
        t=struct.unpack_from('>I',d,p)[0]; s=p; p+=4
        if t==1:
            e=d.index(0,p); stack.append(bytes(d[p:e])); p=(e+4)&~3
        elif t==2: stack.pop()
        elif t==3:
            n,no=struct.unpack_from('>2I',d,p); a=off+strs+no; name=bytes(d[a:d.index(0,a)]); v=p+8
            p=(v+n+3)&~3
            if stack[-1]==b'pinctrl@1000000':
                if name==b'reg-names':
                    assert d[v:v+13]==b'pinctrl_regs\0'; d[v+11]=ord('x'); done.append(name)
                elif name in (b'gpio-controller',b'interrupt-controller',b'#gpio-cells',b'#interrupt-cells'):
                    d[s:p]=struct.pack('>I',4)*((p-s)//4); done.append(name)
        elif t==9: break
    assert len(done)==5,done
def check(off):
    size,os_,strs=struct.unpack_from('>3I',d,off+4)
    p=off+os_; st=[]; props={}
    while True:
        t=struct.unpack_from('>I',d,p)[0]; p+=4
        if t==1: e=d.index(0,p); st.append(bytes(d[p:e])); p=(e+4)&~3
        elif t==2: st.pop()
        elif t==3:
            n,no=struct.unpack_from('>2I',d,p); a=off+strs+no
            if st[-1]==b'pinctrl@1000000': props[bytes(d[a:d.index(0,a)])]=bytes(d[p+8:p+8+n])
            p=(p+8+n+3)&~3
        elif t==4: continue
        elif t==9: break
        else: raise ValueError(t)
    assert not st and props[b'reg-names']==b'pinctrl_regx\0' and b'interrupt-controller' not in props
    print(sorted(props))
i=0;n=0
while True:
    i=d.find(b'\xd0\x0d\xfe\xed',i)
    if i<0: break
    s=struct.unpack_from('>I',d,i+4)[0]
    if 1000<s<2000000: patch(i); check(i); n+=1; i+=s
    else: i+=4
assert n==4
ks,_,rs,_,ss,_,_,ps,dts=struct.unpack_from('<9I',d,8)
pg=lambda x:(x+ps-1)//ps*ps
def sha(buf,with_dt):
    h=hashlib.sha1();o=ps
    for z in (ks,rs,ss)+((dts,) if with_dt else ()):
        h.update(buf[o:o+z]); h.update(struct.pack('<I',z)); o+=pg(z)
    return h.digest()
orig=open('/mnt/user-data/uploads/t713_v23_boot.img','rb').read()
for w in (False,True):
    if sha(orig,w)==orig[576:596]: d[576:596]=sha(d,w); print('id updated',w); break
else: print('id not standard; unchanged', orig[576:596].hex())
open('/mnt/user-data/outputs/t713_v24_boot.img','wb').write(d)
print(len(d),hashlib.md5(d).hexdigest(),sum(a!=b for a,b in zip(d,orig)))
