from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('Poppins-Bold.ttf',38)
N=[('tele','E','1. Dessin animé télé'),('cinquante','F','2. Cartoon années 50'),('gros','G','3. BD gros nez'),('anime','H','4. Anime'),('stop','I','5. Conte gothique'),('bd','K','6. Comics')]
for v,o in(('scene','lettres-da'),('portrait','lettres-da-visages')):
    S=Image.new('RGB',(2160,2*1000),'#121014');d=ImageDraw.Draw(S)
    for i,(n,k,t) in enumerate(N):
        im=Image.open(f's_{n}_{v}{k}.png').convert('RGB');x,y=(i%3)*720,(i//3)*1000;S.paste(im.resize((716,895),Image.LANCZOS),(x+2,y+100));d.text((x+360,y+52),t,font=f,fill='white',anchor='mm')
        if v=='scene':im.save(f'envoi/lettres-da-{t[0]}.jpg',quality=93)
    S.save(f'envoi/{o}.jpg',quality=92)
