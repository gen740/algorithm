from pathlib import Path
p=Path('prev.c').read_text()
def save(name,s):
 d=Path('src')/name
 d.mkdir(exist_ok=True,parents=True)
 (d/'reflect16.c').write_text(s)
save('prev',p)
def compact(s):
 s=s.replace('#else\n#  define R16_FCMA 0','''#elif R16 == 1
#  define R16_FCMA 0
#  define R16_TW VTW1
#  define R16_TWVL TWVL1
#  define R16_TF XSIMD(dft_t1fsimd_genus)
#  define R16_TB XSIMD(dft_t1bsimd_genus)
#  define ADDI VFMAI
#  define SUBI VFNMSI
#else
#  define R16_FCMA 0''').replace('#else\n               z = backward ? BYTW2', '''#elif R16 == 1
               z = backward ? BYTW1(w,z) : BYTWJ1(w,z);
#else
               z = backward ? BYTW2''')
 return s
def rotate(s):
 return s.replace('#  define ADDI VFMAI\n#  define SUBI VFNMSI','''#  define ADDI(x,y) rotate_add(x,1,y)
#  define SUBI(x,y) rotate_add(x,-1,y)''')
def wide(s):
 return s.replace('else { TLOOP(in,back,rs,ms)',r'''else if (R16 == 1 && ms == 2 && rs == 128) { TLOOP(in,back,128,2) } \
     else { TLOOP(in,back,rs,ms)''')
save('compact',compact(p))
save('rot',rotate(p))
save('wide',wide(p))
save('combo',wide(rotate(compact(p))))
save('wr',wide(rotate(p)))
