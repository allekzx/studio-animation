from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('Poppins-Bold.ttf',42)
N=[('bd','A. Bande dessinée'),('ps1','B. Console 1997'),('papier','C. Papier plié'),('geo','D. Formes pures'),('r30','E. Cartoon 1930'),('ombre','F. Théâtre d’ombres')]
S=Image.new('RGB',(2160,2010),'#121014')
for i,(v,t) in enumerate(N):
    im=Image.open(f'da_{v}.jpg').resize((720,900),Image.LANCZOS);x,y=(i%3)*720,(i//3)*1005;S.paste(im,(x,y+105));ImageDraw.Draw(S).text((x+360,y+54),t,font=F,fill='white',anchor='mm')
    Image.open(f'da_{v}.jpg').save(f'envoi/8h12-DA-{t[0]}.jpg',quality=94)
S.save('envoi/8h12-directions-artistiques.jpg',quality=93)
