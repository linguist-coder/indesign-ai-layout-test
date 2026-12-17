"""Flat product drawings, 800 x 1100 px. Drawn by this script, no photos."""
from pathlib import Path
from PIL import Image, ImageDraw
H = Path(__file__).parent; S = 2; W, HH = 800*S, 1100*S
BG = {"WT":"#E6EEF0","PG":"#F1ECE1","DE":"#E9ECE4"}; INK="#24424A"; A="#2F7F86"; B="#D98E4A"; L="#FFFFFF"; G="#9FB3B6"
def new(c):
    im = Image.new("RGB",(W,HH),BG[c]); return im, ImageDraw.Draw(im)
def s(*v): return [x*S for x in v]
def rr(d,box,f,r=16,o=None): d.rounded_rectangle(s(*box),r*S,fill=f,outline=o,width=6*S if o else 0)
def ln(d,p,f,w): d.line(s(*p),fill=f,width=w*S,joint="curve")
def wt201(d): d.polygon(s(380,180,420,180,440,820,400,920,360,820),fill=A); d.polygon(s(385,880,415,880,400,920),fill=INK); rr(d,(378,140,422,190),B,6)
def wt202(d): rr(d,(360,200,440,700),INK,30); d.polygon(s(365,700,435,700,418,860,382,860),fill=B); rr(d,(440,230,458,460),G,6)
def wt203(d): rr(d,(350,300,450,800),A,20); rr(d,(365,230,435,310),INK,10); d.polygon(s(375,800,425,800,415,880,385,860),fill=INK)
def wt204(d): rr(d,(250,400,550,700),G,30); d.ellipse(s(300,480,380,560),fill=INK); d.ellipse(s(420,470,520,570),fill=INK); rr(d,(250,620,550,700),A,20)
def wt205(d): rr(d,(220,440,580,660),L,24); rr(d,(340,440,580,660),A,10)
def wt206(d):
    rr(d,(160,320,640,780),B,20)
    for i in range(6): rr(d,(190+i*70,420,245+i*70,750),"#C27A3A",8)
    ln(d,(640,540,700,540),INK,10)
def pg301(d):
    rr(d,(220,260,580,820),L,8)
    for i in range(1,9): ln(d,(220+i*40,320,220+i*40,820),"#D5DEDF",2)
    for i in range(0,13): ln(d,(220,320+i*40,580,320+i*40),"#D5DEDF",2)
    rr(d,(220,260,580,320),A,8)
def pg302(d): rr(d,(120,380,680,760),INK,14); rr(d,(150,410,650,730),L,6); ln(d,(400,410,400,730),G,6); [ln(d,(180,470+i*50,370,470+i*50),G,4) for i in range(5)]; [ln(d,(430,470+i*50,620,470+i*50),G,4) for i in range(5)]
def pg303(d): rr(d,(200,480,600,800),B,14); [rr(d,(230,380+i*26,570,520+i*26),L,6,G) for i in range(4)]; rr(d,(200,540,600,800),B,14)
def pg305(d): rr(d,(100,400,700,780),L,6); rr(d,(100,740,700,780),A,6); [ln(d,(140,470+i*60,660,470+i*60),"#D5DEDF",3) for i in range(4)]
def pg306(d):
    for i,c in enumerate([A,B,INK,G,"#B7C96A"]): rr(d,(220,340+i*90,520,410+i*90),c,6); rr(d,(440,340+i*90,580,410+i*90),L,6)
def de101(d): rr(d,(140,480,660,760),INK,20); rr(d,(180,440,620,560),L,6); rr(d,(140,560,660,760),"#3A5B63",20); rr(d,(320,560,480,630),L,20)
def de102(d): rr(d,(100,420,700,460),B,8); rr(d,(130,460,170,780),"#B8743A",4); rr(d,(630,460,670,780),"#B8743A",4); rr(d,(170,640,630,670),B,6); rr(d,(230,180,570,400),INK,12); rr(d,(380,400,420,420),INK,2)
def de103(d): rr(d,(180,620,640,780),INK,40); d.ellipse(s(240,400,520,680),fill=A); d.ellipse(s(320,480,440,600),fill=L); d.polygon(s(560,560,640,600,640,660,560,640),fill=G); ln(d,(380,400,600,560),"#CFE3E4",10)
def de105(d): ln(d,(300,820,240,540,460,320),INK,22); d.polygon(s(400,250,560,330,600,470,340,360),fill=A); rr(d,(230,800,370,900),INK,12); rr(d,(120,850,700,880),B,4); d.ellipse(s(225,525,255,555),fill=B)
def de106(d):
    rr(d,(100,480,700,540),G,10)
    for i in range(6): rr(d,(130+i*96,470,190+i*96,620),A if i%2 else INK,10)
for k,f in list(globals().items()):
    if callable(f) and k[:2] in("wt","pg","de") and k[2:].isdigit():
        im,d=new(k[:2].upper()); f(d); im.resize((800,1100),Image.LANCZOS).save(H/f"{k[:2].upper()}-{k[2:]}.png",dpi=(300,300))
fs=sorted(H.glob("*-*.png")); sh=Image.new("RGB",(len(fs)//2*160+160,460),"white")
for i,f in enumerate(fs): sh.paste(Image.open(f).resize((150,206)),((i%9)*160+5,(i//9)*225+5))
sh.save(H.parent/"build/images_sheet.png"); print(len(fs))
