#!/usr/bin/env python3
"""Grandpa napping through his surprise birthday - pure stdlib PNG art."""
import math, os, random, struct, zlib

W = H = 1024
buf = bytearray(W * H * 3)

def blend(x, y, c, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1:
            buf[i:i+3] = bytes(c)
        else:
            for k in range(3):
                buf[i+k] = int(buf[i+k] * (1-a) + c[k] * a)

def rect(x0, y0, x1, y1, c, a=1.0):
    for y in range(max(0,int(y0)), min(H,int(y1))):
        for x in range(max(0,int(x0)), min(W,int(x1))):
            blend(x, y, c, a)

def ellipse(cx, cy, rx, ry, c, a=1.0):
    for y in range(max(0,int(cy-ry)), min(H,int(cy+ry)+1)):
        t = (y-cy)/ry if ry else 0
        if abs(t) > 1: continue
        dx = rx * math.sqrt(max(0, 1-t*t))
        for x in range(max(0,int(cx-dx)), min(W,int(cx+dx)+1)):
            blend(x, y, c, a)

def circle(cx, cy, r, c, a=1.0):
    ellipse(cx, cy, r, r, c, a)

def ring(cx, cy, r, wdt, c, a=1.0, a0=0, a1=360):
    steps = max(24, int(r*4))
    for i in range(steps+1):
        ang = math.radians(a0 + (a1-a0)*i/steps)
        circle(cx+r*math.cos(ang), cy+r*math.sin(ang), wdt/2, c, a)

def line(x0, y0, x1, y1, wdt, c, a=1.0):
    n = max(2, int(math.hypot(x1-x0, y1-y0)*2))
    for i in range(n+1):
        t = i/n
        circle(x0+(x1-x0)*t, y0+(y1-y0)*t, wdt/2, c, a)

def poly(pts, c, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(max(0,int(min(ys))), min(H,int(max(ys))+1)):
        xs = []
        for (x0,y0),(x1,y1) in zip(pts, pts[1:]+pts[:1]):
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y-y0)*(x1-x0)/(y1-y0))
        xs.sort()
        for i in range(0, len(xs)-1, 2):
            for x in range(max(0,int(xs[i])), min(W,int(xs[i+1])+1)):
                blend(x, y, c, a)

def rrect(x0, y0, x1, y1, r, c, a=1.0):
    rect(x0+r, y0, x1-r, y1, c, a); rect(x0, y0+r, x1, y1-r, c, a)
    for cx, cy in [(x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r)]:
        circle(cx, cy, r, c, a)

def outline_rrect(x0,y0,x1,y1,r,wdt,c):
    line(x0+r,y0,x1-r,y0,wdt,c); line(x0+r,y1,x1-r,y1,wdt,c)
    line(x0,y0+r,x0,y1-r,wdt,c); line(x1,y0+r,x1,y1-r,wdt,c)
    ring(x0+r,y0+r,r,wdt,c,1,180,270); ring(x1-r,y0+r,r,wdt,c,1,270,360)
    ring(x1-r,y1-r,r,wdt,c,1,0,90); ring(x0+r,y1-r,r,wdt,c,1,90,180)

# palette
INK=(62,38,48); CREAM=(255,243,214); WALL=(255,214,165); WALL2=(255,190,140)
FLOOR=(166,103,72); RUG=(190,62,84); TEAL=(38,166,154); RED=(232,72,85)
YEL=(255,196,64); PINK=(255,138,171); BLUE=(84,145,255); PUR=(150,96,220)
GREEN=(92,184,92); SKIN=(255,205,160); SKIN2=(242,178,128); BROWN=(110,66,42)
WHITE=(255,252,245); GREY=(235,235,240)

def background():
    for y in range(H):
        t=y/H
        c=tuple(int(WALL[i]*(1-t)+WALL2[i]*t) for i in range(3)) if y<760 else FLOOR
        rect(0,y,W,y+1,c)
    # floor boards
    for x in range(-200,1200,130):
        line(x,1024,x+180,760,4,(140,82,54),0.55)
    line(0,760,1024,760,8,(140,82,54))
    # rug
    ellipse(512,905,470,125,RUG); ellipse(512,905,405,100,(214,88,104))
    ellipse(512,905,330,76,(232,120,120))
    # window / picture frames
    rrect(52,150,212,360,14,(255,248,220)); outline_rrect(52,150,212,360,14,8,BROWN)
    rect(66,164,198,346,(170,220,255)); circle(160,210,28,YEL)
    poly([(66,346),(120,255),(165,315),(198,275),(198,346)],(110,190,120))
    rrect(815,145,975,330,14,(255,248,220)); outline_rrect(815,145,975,330,14,8,BROWN)
    rect(829,159,961,316,(255,225,235)); circle(895,225,42,PINK); circle(895,225,24,YEL)
    for i in range(8):
        a=i*math.pi/4; line(895,225,895+62*math.cos(a),225+62*math.sin(a),7,TEAL)
    # bunting two swags
    cols=[RED,YEL,TEAL,PINK,BLUE,GREEN,PUR]
    for swag,(x0,x1,yt) in enumerate([(0,540,18),(484,1024,18)]):
        pts=[]
        for i in range(41):
            t=i/40; x=x0+(x1-x0)*t; y=yt+95*math.sin(math.pi*t)
            pts.append((x,y))
        for a,b in zip(pts,pts[1:]): line(a[0],a[1],b[0],b[1],5,INK)
        for i in range(9):
            t=(i+0.5)/9; x=x0+(x1-x0)*t; y=yt+95*math.sin(math.pi*t)
            poly([(x-34,y),(x+34,y),(x,y+72)],cols[(i+swag*3)%len(cols)])
            circle(x,y+24,6,WHITE,0.75)
    # streamers
    rng=random.Random(7)
    for sx,col in [(70,RED),(955,TEAL),(250,PUR),(775,YEL)]:
        pts=[(sx+22*math.sin(i/5),120+i*9) for i in range(28)]
        for a,b in zip(pts,pts[1:]): line(a[0],a[1],b[0],b[1],7,col,0.9)

def balloon(cx,cy,r,c):
    line(cx,cy+r,cx+18,cy+r+150,3,INK,0.7)
    ellipse(cx,cy,r*0.82,r,c); ellipse(cx-r*0.3,cy-r*0.35,r*0.22,r*0.34,WHITE,0.55)
    poly([(cx-10,cy+r-4),(cx+10,cy+r-4),(cx,cy+r+16)],c)

def confetti():
    rng=random.Random(42); cols=[RED,YEL,TEAL,PINK,BLUE,GREEN,PUR,WHITE]
    for _ in range(260):
        x=rng.uniform(15,1009); y=rng.uniform(90,980); c=rng.choice(cols)
        if rng.random()<0.5:
            circle(x,y,rng.uniform(3,7),c,0.95)
        else:
            a=rng.uniform(0,6.28); l=rng.uniform(10,22)
            line(x,y,x+l*math.cos(a),y+l*math.sin(a),6,c,0.95)

def party_hat(cx,cy,w,h,c,tilt=0):
    poly([(cx-w/2+tilt,cy),(cx+w/2+tilt,cy),(cx+tilt*2,cy-h)],c)
    for i in range(1,4):
        t=i/4; y=cy-h*t; half=w/2*(1-t)
        line(cx-half+tilt*(1+t),y,cx+half+tilt*(1+t),y,7,WHITE,0.8)
    circle(cx+tilt*2,cy-h,13,YEL)

def face(cx,cy,r,skin,mood="wow"):
    circle(cx,cy,r,skin)
    circle(cx-r*0.55,cy+r*0.25,r*0.22,PINK,0.55); circle(cx+r*0.55,cy+r*0.25,r*0.22,PINK,0.55)
    if mood=="wow":
        circle(cx-r*0.34,cy-r*0.12,r*0.13,WHITE); circle(cx+r*0.34,cy-r*0.12,r*0.13,WHITE)
        circle(cx-r*0.34,cy-r*0.10,r*0.06,INK); circle(cx+r*0.34,cy-r*0.10,r*0.06,INK)
        ring(cx-r*0.34,cy-r*0.34,r*0.18,5,INK,1,200,330); ring(cx+r*0.34,cy-r*0.34,r*0.18,5,INK,1,210,340)
        ellipse(cx,cy+r*0.42,r*0.20,r*0.27,(120,40,50)); ellipse(cx,cy+r*0.55,r*0.13,r*0.12,PINK)
    elif mood=="shh":
        circle(cx-r*0.34,cy-r*0.12,r*0.07,INK); circle(cx+r*0.34,cy-r*0.12,r*0.07,INK)
        ring(cx-r*0.34,cy-r*0.36,r*0.18,5,INK,1,200,330); ring(cx+r*0.34,cy-r*0.36,r*0.18,5,INK,1,210,340)
        ellipse(cx,cy+r*0.40,r*0.13,r*0.18,(120,40,50))
    else: # grin
        ring(cx-r*0.34,cy-r*0.05,r*0.16,6,INK,1,180,360); ring(cx+r*0.34,cy-r*0.05,r*0.16,6,INK,1,180,360)
        ring(cx,cy+r*0.28,r*0.34,7,INK,1,15,165)

def person_left():
    # mum with cake, frozen mid-shout turning to shh
    # legs/dress
    poly([(150,985),(205,700),(285,700),(330,985)],TEAL)
    poly([(150,985),(330,985),(315,905),(168,905)],(28,140,132))
    ellipse(175,992,42,16,INK); ellipse(305,992,42,16,INK)
    # torso
    rrect(178,540,312,735,42,(46,184,170))
    # hair + face
    circle(245,455,78,BROWN); rect(168,440,322,610,BROWN)
    face(245,470,62,SKIN,"shh")
    poly([(183,455),(245,390),(307,455),(285,420),(245,438),(205,420)],BROWN)
    party_hat(278,405,72,105,PINK,8)
    # arm raised with confetti popper, other shushing
    line(195,580,105,470,34,SKIN); circle(100,462,24,SKIN)
    poly([(78,430),(118,410),(112,478),(72,488)],PUR)
    for dx,dy,c in [(-45,-55,RED),(-10,-75,YEL),(35,-60,TEAL),(-65,-15,PINK),(15,-30,BLUE)]:
        line(95,425,95+dx,425+dy,7,c); circle(95+dx,425+dy,7,c)
    line(300,600,272,548,30,SKIN); circle(278,556,22,SKIN)
    line(252,532,252,482,15,SKIN)  # clear vertical shh finger over lips
    circle(252,478,10,SKIN)

def cake(cx,cy):
    # held in front, big and readable
    ellipse(cx,cy+118,150,28,(210,215,225)); ellipse(cx,cy+112,150,28,WHITE)
    rrect(cx-118,cy+28,cx+118,cy+112,16,(255,170,190))
    rrect(cx-92,cy-38,cx+92,cy+36,16,(255,240,205))
    for x in range(int(cx-105),int(cx+110),30):
        circle(x,cy+34,15,(255,240,205))
    for x in range(int(cx-80),int(cx+85),32):
        circle(x,cy-34,13,PINK)
    # cherries
    for x in [cx-70,cx-25,cx+25,cx+70]:
        circle(x,cy-48,13,RED); circle(x-4,cy-52,4,WHITE,0.8)
    # candles 5 flames
    for i,x in enumerate([cx-64,cx-32,cx,cx+32,cx+64]):
        rect(x-7,cy-112,x+7,cy-52,[BLUE,YEL,TEAL,PINK,PUR][i])
        circle(x,cy-132,30,YEL,0.20)
        ellipse(x,cy-132,13,24,(255,150,40)); ellipse(x,cy-126,7,15,YEL)
    # hands under plate
    circle(cx-105,cy+122,24,SKIN); circle(cx+105,cy+122,24,SKIN)

def kid_left():
    # small kid bottom-left blowing party horn, eyes wide at grandpa
    poly([(62,990),(82,820),(168,820),(190,990)],YEL)
    rrect(72,735,180,855,34,(255,170,60))
    circle(126,680,56,SKIN2)
    poly([(72,665),(126,610),(180,665),(160,632),(126,648),(92,632)],INK)
    face(126,688,50,SKIN2,"wow")
    party_hat(150,632,62,92,BLUE,6)
    line(170,780,245,720,28,SKIN2); circle(250,716,20,SKIN2)
    # party blower toward centre, unrolled
    poly([(165,712),(300,682),(300,700),(168,728)],RED)
    circle(305,691,14,YEL)
    line(82,790,35,880,26,SKIN2); circle(32,888,19,SKIN2)

def person_right():
    # dad arms up SURPRISE, mouth open
    rect(742,760,800,985,(70,90,160)); rect(825,760,883,985,(70,90,160))
    ellipse(765,992,44,16,INK); ellipse(860,992,44,16,INK)
    rrect(725,535,900,785,44,RED)
    rect(725,700,900,735,WHITE,0.85)
    # arms up
    line(740,575,655,430,36,SKIN2); circle(648,420,25,SKIN2)
    for dx,dy in [(-22,-28),(0,-36),(22,-28)]:
        line(648,420,648+dx,420+dy,10,SKIN2)
    line(888,575,965,445,36,SKIN2); circle(970,435,25,SKIN2)
    for dx,dy in [(-20,-30),(2,-38),(24,-28)]:
        line(970,435,970+dx,435+dy,10,SKIN2)
    circle(812,462,66,SKIN2)
    poly([(748,450),(812,388),(878,450),(850,415),(812,432),(775,415)],(45,35,35))
    face(812,472,60,SKIN2,"wow")
    party_hat(812,408,76,112,TEAL,-6)

def girl_right():
    # girl holding gift, tiptoeing
    poly([(855,990),(885,825),(965,825),(995,990)],PUR)
    rrect(868,740,982,860,36,PINK)
    circle(925,682,54,SKIN)
    circle(872,665,30,BROWN); circle(978,665,30,BROWN); rect(872,640,978,735,BROWN)
    face(925,690,48,SKIN,"grin")
    party_hat(900,638,60,88,YEL,-8)
    # gift box in front
    rrect(852,815,985,930,10,TEAL); rect(908,815,930,930,YEL); rect(852,862,985,884,YEL)
    ring(895,808,24,10,YEL,1,180,360); ring(945,808,24,10,YEL,1,180,360)
    circle(855,880,20,SKIN); circle(982,880,20,SKIN)

def grandpa():
    # big armchair
    ellipse(512,935,255,62,(90,45,60),0.35)
    rrect(322,380,702,880,90,(146,64,88))
    rrect(352,410,672,850,75,(172,82,108))
    # chair tuft buttons
    for x in [410,512,614]:
        for y in [470,560]:
            circle(x,y,10,(120,48,72))
    # armrests
    rrect(300,640,430,880,55,(146,64,88)); rrect(594,640,724,880,55,(146,64,88))
    ellipse(365,660,68,42,(190,96,124)); ellipse(659,660,68,42,(190,96,124))
    # body: cardigan + belly, slumped
    ellipse(512,690,150,175,(86,128,180))
    ellipse(512,725,112,125,(104,150,205))
    poly([(512,545),(455,650),(512,790),(569,650)],(255,240,210))  # shirt V
    for y in [640,700,760]:
        circle(512,y,9,INK)
    # blanket over lap
    poly([(385,790),(639,790),(665,925),(359,925)],(255,196,64))
    for x in range(390,660,54):
        line(x,795,x-12,920,10,(232,150,50),0.8)
    line(365,850,660,850,10,(232,150,50),0.8)
    # legs / slippers poking out
    rect(420,900,478,965,(90,90,120)); rect(546,900,604,965,(90,90,120))
    ellipse(438,972,52,24,RED); ellipse(586,972,52,24,RED)
    circle(405,958,18,WHITE); circle(620,958,18,WHITE)
    # arms resting, hands on belly
    line(400,610,455,745,52,(86,128,180)); line(624,610,569,745,52,(86,128,180))
    circle(468,758,30,SKIN); circle(556,758,30,SKIN)
    for dx in [-16,0,16]:
        line(468+dx,745,468+dx,772,7,(220,160,115))
        line(556+dx,745,556+dx,772,7,(220,160,115))
    # head tilted to his left (viewer right), asleep
    hx,hy=540,470
    # white side hair
    circle(hx-72,hy+8,42,WHITE); circle(hx+70,hy-18,40,WHITE)
    circle(hx,hy,82,SKIN)
    ellipse(hx,hy+58,62,58,WHITE)  # beard
    ellipse(hx-8,hy+42,48,42,(245,245,248))
    # bald shine + few hairs
    ellipse(hx-22,hy-52,34,18,WHITE,0.55)
    for dx in [-30,-8,16]:
        ring(hx+dx,hy-72,18,5,WHITE,1,190,320)
    # closed eyes: thick downward lashes, unmistakably asleep; bushy brows
    ring(hx-34,hy-22,22,9,WHITE,1,195,345); ring(hx+36,hy-28,22,9,WHITE,1,195,345)
    for ex,ey in [(hx-34,hy-8),(hx+36,hy-14)]:
        line(ex-20,ey-6,ex-7,ey+6,8,INK); line(ex-7,ey+6,ex+8,ey+6,8,INK); line(ex+8,ey+6,ex+20,ey-6,8,INK)
    # nose, rosy cheeks, small round snoring mouth in beard + drool drop
    ellipse(hx+2,hy+16,17,24,SKIN2); circle(hx-56,hy+22,20,PINK,0.6); circle(hx+58,hy+14,20,PINK,0.6)
    ellipse(hx+4,hy+60,17,21,(120,40,50)); ellipse(hx+4,hy+70,10,9,PINK)
    ellipse(hx+26,hy+84,6,11,(150,210,255),0.9)
    # glasses askew, one lens slipped
    ring(hx-36,hy-8,34,6,INK); ring(hx+42,hy-22,34,6,INK)
    line(hx-2,hy-16,hx+10,hy-22,6,INK); line(hx-70,hy-14,hx-92,hy-28,6,INK)
    # party hat sliding off sideways
    party_hat(hx+62,hy-62,78,110,RED,26)
    # snore bubble
    circle(hx+92,hy+42,20,(190,225,255),0.75); circle(hx+84,hy+34,6,WHITE,0.9)
    circle(hx+122,hy+18,13,(190,225,255),0.65)

def zzz():
    # big Z letters drifting up-right from grandpa
    def z(x,y,s,c,wdt):
        line(x,y,x+s,y,wdt,c); line(x+s,y,x,y+s,wdt,c); line(x,y+s,x+s,y+s,wdt,c)
    z(655,360,46,BLUE,13); z(715,285,64,PUR,16); z(800,185,88,TEAL,20)
    for x,y,r in [(640,430,7),(700,380,6),(790,300,7)]:
        circle(x,y,r,BLUE,0.7)

def extras():
    balloon(88,300,62,RED); balloon(150,205,52,YEL); balloon(935,285,60,BLUE); balloon(875,195,48,PINK)
    balloon(705,150,42,GREEN); balloon(318,150,42,PUR)
    # gift pile floor centre-left/right
    rrect(300,905,385,985,8,BLUE); rect(334,905,352,985,WHITE); rect(300,938,385,954,WHITE)
    rrect(640,915,718,990,8,GREEN); rect(670,915,688,990,YEL)
    # party cups on floor
    for x,c in [(405,RED),(612,TEAL)]:
        poly([(x,935),(x+42,935),(x+36,985),(x+6,985)],c)

def draw():
    background()
    extras()
    person_left(); person_right()
    kid_left(); girl_right()
    grandpa()
    # dad's raised arm redrawn in front of the chair so the SURPRISE reads
    line(742,575,668,438,36,SKIN2); circle(660,428,26,SKIN2)
    for dx,dy in [(-24,-28),(-2,-38),(22,-30)]:
        line(660,428,660+dx,428+dy,11,SKIN2)
    cake(262,752)
    zzz()
    confetti()
    # warm vignette corners
    for i in range(28):
        a=0.012
        rect(0,i,W,i+1,(120,50,30),a*(28-i)/28)
        rect(0,H-1-i,W,H-i,(80,30,40),a*(28-i)/28)

def save_png(path):
    raw=b"".join(b"\x00"+bytes(buf[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(tag,data):
        return struct.pack(">I",len(data))+tag+data+struct.pack(">I",zlib.crc32(tag+data)&0xffffffff)
    png=(b"\x89PNG\r\n\x1a\n"
         +chunk(b"IHDR",struct.pack(">IIBBBBB",W,H,8,2,0,0,0))
         +chunk(b"IDAT",zlib.compress(raw,9))
         +chunk(b"IEND",b""))
    with open(path,"wb") as f:
        f.write(png)
    return len(png)

def main():
    out=os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out,exist_ok=True)
    draw()
    n=save_png(os.path.join(out,"entry.png"))
    print(f"entry.png {W}x{H} {n} bytes -> {out}")

if __name__=="__main__":
    main()
