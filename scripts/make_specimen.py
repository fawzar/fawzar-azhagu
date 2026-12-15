from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
p=ROOT/'fonts/ttf/FawzarAzhagu-Bold.ttf'
im=Image.new('RGB',(1800,2300),'#faf3e3')
d=ImageDraw.Draw(im)
def font(s):return ImageFont.truetype(str(p),s,layout_engine=ImageFont.Layout.RAQM)
def center(s,y,size,fill='#241f1b',maxw=1580):
    f=font(size);box=d.textbbox((0,0),s,font=f)
    while box[2]-box[0]>maxw:
        size-=2;f=font(size);box=d.textbbox((0,0),s,font=f)
    d.text(((1800-(box[2]-box[0]))/2-box[0],y-box[1]),s,font=f,fill=fill)
d.rounded_rectangle((50,50,1750,2250),radius=24,outline='#b99b63',width=3)
# Subtle botanical-style border accent without distracting from actual glyphs.
for x,y in [(100,100),(1700,100),(100,2200),(1700,2200)]:
    d.ellipse((x-5,y-5,x+5,y+5),fill='#b99b63')
center('FAWZAR TYPE STUDIO',100,42,'#574432')
center('Azhagu',196,108,'#b51219')
center('தமிழ்',350,310,'#b70e16')
center('அழகு',820,300,'#221e1c')
d.line((155,1220,1645,1220),fill='#b99b63',width=3)
center('TAMIL DISPLAY  /  BOLD  /  VERSION 1.000',1262,31)
center('அழகிய தமிழ் எழுத்துகள்',1366,100)
center('அ ஆ இ ஈ உ ஊ எ ஏ ஐ ஒ ஓ ஔ ஃ',1550,85)
center('க ங ச ஞ ட ண த ந ப ம ய ர ல வ ழ ள ற ன',1700,77)
center('க கா கி கீ கு கூ கெ கே கை கொ கோ கௌ க்',1830,74)
center('கலை · இலக்கியம் · வணக்கம்',1960,77)
center('Fawzar Azhagu    0123456789',2110,52)
im.save(ROOT/'documentation/FawzarAzhagu-Specimen.png')
# Explicit shaping chart: one cell per written syllable, ensuring every last
# column is on canvas even where a glyph is wide.
consonants='கஙசஞடணதநபமயரலவழளறனஜஷஸஹஶ'
signs=['','ா','ி','ீ','ு','ூ','ெ','ே','ை','ொ','ோ','ௌ','்']
cw=230;rh=112;left=70;top=220
w=left*2+cw*len(signs);h=top+rh*len(consonants)+70
q=Image.new('RGB',(w,h),'#ffffff');e=ImageDraw.Draw(q)
def fit_cell(txt,x,y):
    po=font(65);b=e.textbbox((0,0),txt,font=po)
    while b[2]-b[0]>cw-18 or b[3]-b[1]>rh-20:
        po=font(po.size-2);b=e.textbbox((0,0),txt,font=po)
    e.text((x+(cw-(b[2]-b[0]))/2-b[0],y+(rh-(b[3]-b[1]))/2-b[1]),txt,font=po,fill='#1c1c1c')
e.text((left,28),'FAWZAR AZHAGU — SHAPING PROOF',font=font(55),fill='#971019')
e.text((left,112),'23 consonant forms × 13 vowel / pulli forms',font=font(37),fill='#666666')
for i,c in enumerate(consonants):
    y=top+i*rh
    if i%2==0:e.rectangle((left,y,w-left,y+rh),fill='#f6f3ec')
    for j,s in enumerate(signs):fit_cell(c+s,left+j*cw,y)
q.save(ROOT/'documentation/FawzarAzhagu-Tamil-Shaping.png')
