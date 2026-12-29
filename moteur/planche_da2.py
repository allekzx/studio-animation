from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('Poppins-Bold.ttf',44);f=ImageFont.truetype('Poppins-Bold.ttf',40)
N=[('maison','G. Immeuble en coupe'),('camera','H. Caméra de surveillance'),('gravure','I. Gravure noir et rouge'),('anime','J. Anime de nuit'),('peinture','K. Peinture animée')]
S=Image.new('RGB',(2160,2010),'#121014');P=[(0,0),(720,0),(1440,0),(360,1005),(1080,1005)]
for (v,t),(x,y) in zip(N,P):
    im=Image.open(f'd2_{v}.png').convert('RGB');S.paste(im.resize((720,900),Image.LANCZOS),(x,y+105));ImageDraw.Draw(S).text((x+360,y+54),t,font=f,fill='white',anchor='mm');im.resize((1440,1800),Image.LANCZOS).save(f'envoi/8h12-style-{t[0]}.jpg',quality=93)
S.save('envoi/8h12-styles-travailles.jpg',quality=93)
