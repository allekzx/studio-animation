from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('Poppins-Bold.ttf',64);g=ImageFont.truetype('Poppins-Bold.ttf',34);p=ImageFont.truetype('Poppins-Bold.ttf',30)
N=[('E','Dessin animé télé'),('F','Graphisme années 50'),('H','Anime de nuit'),('I','Conte gothique'),('K','Comics noir'),('A','Film peint')];P=('volant','maison','cuisine')
S=Image.new('RGB',(6*360,3*640+90),'#0e0c12');D=ImageDraw.Draw(S)
for i,(v,t) in enumerate(N):
    I=Image.new('RGB',(3*720+40,1280+150),'#0e0c12');d=ImageDraw.Draw(I);d.text((20,72),f'{i+1}. {t}',font=f,fill='white',anchor='lm')
    for j,n in enumerate(P):
        im=Image.open(f'd_{v}_{n}.png').convert('RGB');I.paste(im.resize((720,1280),Image.LANCZOS),(j*730+5,145));S.paste(im.resize((354,630),Image.LANCZOS),(i*360+3,85+j*636))
    I.save(f'envoi/gps-style-{i+1}.jpg',quality=93);D.text((i*360+180,44),f'{i+1}. {t}',font=p,fill='white',anchor='mm')
S.save('envoi/gps-styles-ensemble.jpg',quality=93)
