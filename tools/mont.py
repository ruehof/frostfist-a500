import sys; from PIL import Image
L=sys.argv[2:]; ims=[Image.open(f'tools/winuae/shots/{n}.png').convert('RGB').crop((50,30,720,500)) for n in L]; w,h=ims[0].size; c=2
o=Image.new('RGB',(w*c,h*((len(L)+1)//2)))
for i,m in enumerate(ims): o.paste(m,((i%c)*w,(i//c)*h))
o.save(sys.argv[1])
