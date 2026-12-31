"""ihx (fixed 16K + two 16K overlays) + data banks -> .sms, padded to 1 MB, with the header checksum"""
import sys
rom=bytearray(b'\xff'*65536); hi=0; top={0:0,1:0,2:0,3:0}
for l in open(sys.argv[1]):
    b=bytes.fromhex(l.strip()[1:])
    if b[3]==4: hi=b[4]<<8|b[5]
    if b[3]==0:
        a=(hi<<16)+(b[1]<<8|b[2]); bk=hi
        o=a if hi==0 else hi*0x4000+(a&0xffff)-0x4000
        e=o+b[0]; assert (e-1)//0x4000==bk,('program bank overflow',bk,hex(a)); assert b[0]==0 or all(q==255 for q in rom[o:e]),hex(a)
        rom[o:e]=b[4:4+b[0]]; top[bk]=max(top[bk],e-bk*0x4000)
rom[0x7ff0:0x8000]=b'TMR SEGA\0\0\0\0\x26\x12\0\x4c'
assert top[1]<=0x3ff0
c=sum(rom[:0x7ff0])&0xffff; rom[0x7ffa]=c&255; rom[0x7ffb]=c>>8
rom+=open(sys.argv[2],'rb').read(); assert len(rom)<=1<<20,'over 1 MB'
used=len(rom); rom=rom.ljust(1<<20,b'\xff'); open(sys.argv[3],'wb').write(rom)
print('program: fixed %d, race %d, menus %d, extra %d of 16384; ROM used %d of 1024 KB'%(top[0],top[1],top[2],top[3],used//1024))
