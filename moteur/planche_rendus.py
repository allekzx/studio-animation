from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('Poppins-Bold.ttf',38)
N=[('bd','1. Bande dessinée imprimée'),('peinture','2. Peinture en mouvement'),('carnet','3. Carnet de croquis'),('lumiere','4. Dessin éclairé'),('stop','5. Marionnettes'),('anime','6. Anime')]
for v,o in(('scene','lettres-rendus'),('portrait','lettres-rendus-visages')):
    S=Image.new('RGB',(2160,2*1000),'#121014');d=ImageDraw.Draw(S)
    for i,(n,t) in enumerate(N):
        im=Image.open(f's_{n}_{v}.png').convert('RGB');x,y=(i%3)*720,(i//3)*1000;S.paste(im.resize((716,895),Image.LANCZOS),(x+2,y+100));d.text((x+360,y+52),t,font=f,fill='white',anchor='mm')
        if v=='scene':im.save(f'envoi/lettres-rendu-{t[0]}.jpg',quality=93)
    S.save(f'envoi/{o}.jpg',quality=92)
