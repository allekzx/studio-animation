from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('Poppins-Bold.ttf',52);g=ImageFont.truetype('Poppins-Bold.ttf',32)
N=[('D','1. Très simple','formes lisses, presque rien de détaillé'),('A','2. Rond et doux','un peu de matière'),('B','3. Caricature','silhouettes très marquées, détaillé'),('C','4. Élancé','le plus travaillé : cheveux, peau, laine')]
T=[]
for v,t,u in N:
    tr=Image.open(f'k_{v}_trio.jpg');W=1440;h=round(W*tr.height/tr.width);S=Image.new('RGB',(W,130+h+10+600),'#121014');d=ImageDraw.Draw(S);d.text((40,64),t,font=f,fill='white',anchor='lm');d.text((W-40,66),u,font=g,fill='#c9c2d0',anchor='rm');S.paste(tr.resize((W,h),Image.LANCZOS),(0,130))
    for i,n in enumerate('jeg'):S.paste(Image.open(f'k_{v}_{n}.jpg').resize((480,600),Image.LANCZOS),(i*480,140+h))
    S.save(f'envoi/lettres-personnages-{t[0]}.jpg',quality=93);T.append(S)
P=Image.new('RGB',(2160,2*round(1080*T[0].height/1440)),'#121014');H=P.height//2
for i,t in enumerate(T):P.paste(t.resize((1080,H),Image.LANCZOS),((i%2)*1080,(i//2)*H))
P.save('envoi/lettres-personnages.jpg',quality=92)
