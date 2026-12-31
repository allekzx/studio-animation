from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('Poppins-Bold.ttf',40)
N=[('popup','1. Le livre animé'),('broderie','2. La broderie'),('timbre','3. Les timbres'),('ecrit','4. Le monde écrit à la main'),('boite','5. Dans la boîte aux lettres')]
S=Image.new('RGB',(2160,2010),'#121014');P=[(0,0),(720,0),(1440,0),(360,1005),(1080,1005)]
for (v,t),(x,y) in zip(N,P):
    im=Image.open(f'd_{v}.png').convert('RGB');S.paste(im.resize((720,900),Image.LANCZOS),(x,y+105));ImageDraw.Draw(S).text((x+360,y+54),t,font=f,fill='white',anchor='mm');im.resize((1440,1800),Image.LANCZOS).save(f'envoi/lettres-style-{t[0]}.jpg',quality=93)
S.save('envoi/lettres-styles.jpg',quality=93)
