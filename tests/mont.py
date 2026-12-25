import sys
from PIL import Image
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); a=[Image.open(f).convert('RGB') for f in sys.argv[4:]]; h=int(a[0].height*w/a[0].width)
W=Image.new('RGB',(c*w,h*-(-len(a)//c)))
for i,m in enumerate(a): W.paste(m.resize((w,h)),((i%c)*w,(i//c)*h))
W.save(o)
