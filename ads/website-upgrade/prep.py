"""Sediakan aset: potong produk, bersihkan plate, betulkan teks UI yang rosak."""
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
import numpy as np, os
os.makedirs('build', exist_ok=True)
F='/usr/share/fonts/opentype/inter/Inter-%s.otf'
R=lambda n: Image.open(f'ref/{n}').convert('RGB')
K=4
def cut(im, poly, name, hole=None):
    xs=[p[0] for p in poly]; ys=[p[1] for p in poly]
    x0,y0,x1,y1=min(xs)-4,min(ys)-4,max(xs)+4,max(ys)+4
    c=im.crop((x0,y0,x1,y1)).resize(((x1-x0)*K,(y1-y0)*K),Image.LANCZOS)
    c=c.filter(ImageFilter.UnsharpMask(5,70,2))
    m=Image.new('L',c.size,0); d=ImageDraw.Draw(m)
    t=lambda P:[((x-x0)*K,(y-y0)*K) for x,y in P]
    d.polygon(t(poly),fill=255)
    if hole: d.polygon(t(hole),fill=0)
    m=m.filter(ImageFilter.GaussianBlur(6)).point(lambda v:max(0,min(255,int((v-140)*2.6))))
    c.putalpha(m); c.save(f'build/{name}.png')
s=R('02-spiral.jpg')
P={
'sneakerGrey':[(352,42),(357,32),(370,31),(385,37),(401,42),(420,42),(430,47),(439,63),(446,64),(443,88),(441,101),(430,104),(412,99),(392,83),(368,74),(356,60),(351,48)],
'jeans':[(151,78),(180,60),(200,52),(215,58),(232,68),(244,92),(240,100),(235,107),(218,119),(200,128),(178,113),(157,100),(154,92)],
'briefcase':[(425,720),(449,664),(461,666),(470,655),(485,647),(497,645),(510,651),(517,668),(517,687),(531,697),(526,720),(516,758),(500,758),(470,740),(447,731)],
'satchel':[(236,482),(243,455),(250,440),(258,433),(268,436),(283,449),(293,464),(301,480),(305,497),(301,508),(285,520),(268,528),(250,526),(243,512),(238,498)],
'sneakerBrown':[(424,349),(430,335),(440,320),(447,319),(460,328),(475,328),(487,336),(500,356),(520,374),(523,385),(519,393),(505,393),(480,383),(455,370),(430,357)],
'box':[(524,311),(565,275),(634,292),(637,323),(598,363),(530,343)],
'glasses':[(380,150),(403,150),(420,142),(432,134),(428,128),(440,118),(470,112),(472,133),(465,146),(457,149),(446,142),(440,141),(438,158),(428,168),(415,169),(407,163),(403,156),(382,154)],
'wallet':[(137,494),(142,484),(160,477),(192,494),(196,505),(176,522),(165,516),(140,501)],
'case':[(507,796),(512,787),(548,763),(559,770),(566,787),(561,793),(522,818),(514,813)],
'hoodie':[(334,828),(337,785),(343,767),(357,758),(356,750),(370,742),(390,741),(399,756),(413,768),(421,780),(432,815),(439,848),(438,859),(427,860),(421,835),(416,828),(417,855),(388,863),(360,864),(357,857),(354,840),(349,870),(336,871)],
'shirtBlack':[(128,897),(140,887),(138,878),(165,870),(176,878),(192,877),(203,890),(224,935),(222,940),(180,960),(169,962),(155,945),(129,910)],
'shirtBlue':[(176,1019),(189,1005),(187,992),(212,980),(222,985),(240,984),(255,993),(290,1030),(288,1038),(292,1042),(236,1084),(228,1082),(190,1052),(181,1043),(183,1038),(177,1030)],
'sneakerWhite':[(329,1001),(341,982),(341,975),(350,975),(355,985),(372,984),(385,1000),(398,1018),(402,1035),(395,1041),(380,1041),(360,1030),(340,1017),(331,1012)],
'kraft':[(391,980),(405,964),(448,980),(448,988),(430,1007),(391,992)],
}
H={'briefcase':[(474,671),(484,656),(497,651),(507,661),(509,684),(490,677)],
   'satchel':[(244,477),(251,451),(258,440),(268,443),(286,462),(262,470)]}
for n,p in P.items(): cut(s,p,n,H.get(n))
w=R('05-watak.jpg')
for n,b in {'faceSad':(1064,90,1264,290),'faceHappy':(1058,506,1258,706)}.items():
    w.crop(b).resize((900,900),Image.LANCZOS).filter(ImageFilter.UnsharpMask(6,80,2)).save(f'build/{n}.png')

# plate laptop baharu: buang produk/kad, tinggalkan papan kekunci
a=np.asarray(s).astype(float); h,W,_=a.shape
g=np.linspace(0,1,W)[None,:,None]
sm=lambda c:np.stack([np.convolve(np.pad(c[:,i],40,'edge'),np.ones(81)/81,'valid') for i in range(3)],1)
bg=sm(a[:,3:14].mean(1))[:,None]*(1-g)+sm(a[:,742:753].mean(1))[:,None]*g
m=Image.new('L',(W,h),0); ImageDraw.Draw(m).polygon([(0,1112),(143,1128),(494,1046),(756,1046),(756,h),(0,h)],fill=255)
m=np.asarray(m.filter(ImageFilter.GaussianBlur(3)))[...,None]/255.
o=Image.fromarray((bg*(1-m)+a*m).astype('uint8')).resize((W*2,h*2),Image.LANCZOS)
d=ImageDraw.Draw(o); S2=lambda Q:[(x*2,y*2) for x,y in Q]
d.polygon(S2([(73,842),(76,828),(88,821),(434,797),(444,803),(497,1052),(137,1137)]),fill=(88,92,104))
d.polygon(S2([(76,843),(79,830),(89,824),(433,800),(441,805),(494,1053),(140,1137)]),fill=(16,17,24))
o.save('build/plate2.png')

# patch teks ikut condong skrin
def patch(im,x,y,wd,ht,text,size,slope,lean=-.09,bg=None,fg=(25,25,25),wt='SemiBold',feather=1,pad=0):
    k=6; q=Image.new('L',(im.width,im.height),0)
    pt=lambda u,v:(x+u+lean*v,y+slope*u+v)
    ImageDraw.Draw(q).polygon([pt(0,0),pt(wd,0),pt(wd,ht),pt(0,ht)],fill=255)
    q=q.filter(ImageFilter.GaussianBlur(feather))
    im.paste(Image.new('RGB',im.size,bg or im.getpixel((int(x+2),int(y+2)))),(0,0),q)
    if not text: return
    L=Image.new('L',(wd*k,ht*k),0); ImageDraw.Draw(L).text((pad*k,ht*k/2),text,font=ImageFont.truetype(F%wt,int(size*k)),fill=255,anchor='lm')
    det=1-lean*slope # songsang bagi [u,v]
    co=(k/det,-lean*k/det,k*(-x+lean*y)/det, -slope*k/det,k/det,k*(slope*x-y)/det)
    big=im.resize((im.width,im.height))
    T=L.filter(ImageFilter.GaussianBlur(k/3)).transform(im.size,Image.AFFINE,co,Image.BICUBIC)
    im.paste(Image.new('RGB',im.size,fg),(0,0),T)
o=R('01-lama.jpg').resize((756*2,1344*2),Image.LANCZOS)
def p2(x,y,wd,ht,t,s,sl,**k): patch(o,x*2,y*2,wd*2,ht*2,t,s*2,sl,**k)
p2(170,540,60,12,'Kategori',9,.085,pad=2); p2(400,533,38,14,'Blog',9,.085,wt='Medium',pad=4)
p2(616,525,45,13,'Cart',9,.07,wt='Medium',pad=4)
p2(542,574,68,13,'Produk Baru',9,.09,pad=2); p2(538,621,42,12,'Pilih saiz',7,.09,wt='Regular',pad=2)
p2(535,649,45,12,'Troli',9,.09,pad=2); p2(533,666,38,11,'Subtotal',7,.09,wt='Regular',pad=2); p2(532,677,38,11,'Diskaun',7,.09,wt='Regular',pad=2)
p2(158,670,50,11,'Promosi',9,.09,pad=2)
p2(273,573,150,60,'',9,.085,bg=(216,215,213),feather=6)
p2(276,577,84,18,'Loading products',9.5,.085,bg=(216,215,213),fg=(110,110,110),wt='Regular'); p2(296,596,70,18,'Please wait...',9.5,.085,bg=(216,215,213),fg=(110,110,110),wt='Regular')
p2(601,770,34,44,'',9,.12,bg=(240,238,234),feather=4)
o.save('build/plate1.jpg',quality=95)
o=R('04-tap.jpg').resize((756*2,1344*2),Image.LANCZOS)
p2(278,515,190,28,'Produk Pilihan',17,.125,lean=-.15,pad=1,feather=3,fg=(15,18,30))
p2(238,779,176,27,'Ulasan Pelanggan',17,.15,lean=-.17,pad=1,feather=3,fg=(15,18,30))
p2(285,562,34,12,'Terlaris',8,.10,lean=-.15,bg=(240,133,45),fg=(255,255,255),pad=1,feather=2)
o.save('build/plate4.jpg',quality=95)
# bingkai ketikan: warp setempat di hujung jari
b=np.asarray(o).astype(float); yy,xx=np.mgrid[0:b.shape[0],0:b.shape[1]].astype(float)
cx,cy=1010,2080
for i in range(9):
    amp=(i-4)/4
    r=np.sqrt(((xx-cx-60)/330)**2+((yy-cy)/300)**2); f=np.clip(1-r,0,1)**2*(3-2*np.clip(1-r,0,1))
    f*=np.clip((yy-1845+(xx-960)*0)/130,0,1)
    dx,dy=-13*amp*f*1.0,-15*amp*f
    sx=np.clip(xx-dx,0,b.shape[1]-2); sy=np.clip(yy-dy,0,b.shape[0]-2)
    X=sx.astype(int);Y=sy.astype(int);u=(sx-X)[...,None];v=(sy-Y)[...,None]
    q=(b[Y,X]*(1-u)+b[Y,X+1]*u)*(1-v)+(b[Y+1,X]*(1-u)+b[Y+1,X+1]*u)*v
    Image.fromarray(q.astype('uint8')).save(f'build/tap{i}.jpg',quality=94)
# logo: buang latar putih (alpha daripada kegelapan), potong rapat
q=np.asarray(R('06-logo.png')).astype(float); al=np.clip((250-q.min(2))/60,0,1)
rgb=np.where(al[...,None]>0,(q-255*(1-al[...,None]))/np.maximum(al[...,None],.01),0).clip(0,255)
g=Image.fromarray(np.dstack([rgb,al*255]).astype('uint8'),'RGBA'); g.crop(g.getchannel('A').point(lambda v:255*(v>60)).getbbox()).save('build/logo.png')
