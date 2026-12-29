import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
import glob
F=ImageFont.truetype(glob.glob('/home/claude/studio-animation/polices/*old*')[0],46)
N=[('FILM','1. Film d\u2019animation'),('PATE','2. P\u00e2te \u00e0 modeler'),('FEUTRE','3. Laine et tricot'),('BOIS','4. Bois sculpt\u00e9'),('VINYLE','5. Figurine brillante'),('CONTE','6. Conte sombre')]
for k,o in(('duo','8h12-styles-jour'),('nuit','8h12-styles-nuit')):
    S=Image.new('RGB',(2160,1800))
    for i,(v,t) in enumerate(N):
        im=Image.open(f'duo_{k}_{v}.jpg');
        d=ImageDraw.Draw(im);d.rounded_rectangle((24,24,24+d.textlength(t,F)+44,104),20,fill=(15,12,16));d.text((46,64),t,font=F,fill='white',anchor='lm')
        if k=='duo':im.save(f'envoi/8h12-style-{v.lower()}.jpg',quality=93)
        S.paste(im.resize((720,900),Image.LANCZOS),((i%3)*720,(i//3)*900))
    S.save(f'envoi/{o}.jpg',quality=93)
