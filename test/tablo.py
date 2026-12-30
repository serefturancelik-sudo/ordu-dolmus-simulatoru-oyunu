import sys,glob; from PIL import Image
on,W,H,s=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]) if len(sys.argv)>4 else 2
F=sorted(glob.glob(on+'*.png')); S=Image.new('RGB',(W*s,H*((len(F)+s-1)//s)))
for i,f in enumerate(F): S.paste(Image.open(f).convert('RGB').resize((W,H)),((i%s)*W,(i//s)*H))
S.save(on+'t.jpg',quality=88); print(S.size,len(F))
