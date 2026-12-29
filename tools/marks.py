# outlines of the shapes from tools/marks.mjs, one per thing to light: [path, doll, [[point, x, y] ...]], on the 720 x 1280 stage
import glob,json,re,numpy as np; from PIL import Image; from skimage import measure; from scipy import ndimage as nd
O={}
for f in sorted(glob.glob('shots/marks/*.png'),key=lambda f:(f.split('/')[-1].rsplit('-',1)[0],int(re.search(r'-(\d+)\.png',f)[1]))):
    id=f.split('/')[-1].rsplit('-',1)[0]; a=np.asarray(Image.open(f).convert('L'),float)/255; a=np.pad(nd.gaussian_filter(nd.grey_dilation(a,(5,5)),2.2),2); k=1280/(a.shape[0]-4); d=''
    for c in measure.find_contours(a,.5):
        if len(c)<90: continue
        c=measure.approximate_polygon(c,.7); d+='M'+'L'.join(f'{(x-2)*k:.0f} {(y-2)*k:.0f}' for y,x in c)
    n,q=json.load(open(f[:-3]+'json')); O.setdefault(id,[]).append([d,n,q])
json.dump(O,open('game/src/marks.json','w'),separators=(',',':')); print({k:[len(m[2]) for m in v] for k,v in O.items()})
