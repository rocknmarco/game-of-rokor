#!/usr/bin/env python
"""High-detail, strictly room-derived Tobor art-direction renderer."""
from __future__ import annotations

import json, math, random, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

Q=2; TW=32*Q; TH=24*Q; HUD=24*Q; W=1280*Q; H=696*Q
THEMES={
 'robot3-hd':dict(title='Robot-3 HD Abenteuer',ground='#fff1cf',ground2='#e8cf8c',water=('#293fc8','#425fe0','#9dd8ff'),forest=('#074f28','#07983e','#68df5b'),path=('#d14a3e','#ff8770','#fff0ab'),stone=('#4d4f6e','#8b90aa','#e0e2ef'),wall=('#682c39','#be3f3d','#ff8b57'),roof='#d72d35',accent='#ffe353',soft=False),
 'sunny-ruins':dict(title='Sonnige Inselruinen',ground='#f5df9d',ground2='#ddb86f',water=('#087e9b','#20bec4','#b9f4dd'),forest=('#184d2d','#4c873f','#b4ce64'),path=('#b69a70','#ead3a4','#fff3cb'),stone=('#776d5c','#b9aa89','#f1dcae'),wall=('#806342','#c4a06a','#f1d18c'),roof='#c9683c',accent='#f5c95d',soft=True),
 'aegean-marble':dict(title='Ägäisches Marmorabenteuer',ground='#f3e4b3',ground2='#ccb985',water=('#07578c','#159ac1','#b7eddf'),forest=('#29472f','#64805a','#b7b987'),path=('#a8a39a','#dedbd0','#fffaf0'),stone=('#6d7477','#bcc3c1','#f4eee0'),wall=('#7d8584','#d6d5c8','#fffceb'),roof='#287aa0',accent='#2676a2',soft=True),
 'colonial-tropics':dict(title='Koloniale Tropeninsel',ground='#efca80',ground2='#c89452',water=('#086d79','#15b6aa','#a8f0d0'),forest=('#063f2b','#138957','#74d768'),path=('#736458','#a9967c','#dfcfaf'),stone=('#6c5744','#ae8c66','#e4c18e'),wall=('#8c7960','#e6ddc8','#fff8e8'),roof='#bb4f32',accent='#168c91',soft=True),
 'jade-jungle':dict(title='Jade-Dschungelruinen',ground='#c8b574',ground2='#8e824e',water=('#053f4a','#0d7974','#75c6a3'),forest=('#042d20','#0b663c','#45b058'),path=('#405142','#78806a','#b7b58a'),stone=('#354238','#6d785e','#b0ad7b'),wall=('#354b3d','#6e8063','#b3b984'),roof='#335e45',accent='#19a795',soft=False),
}
ORDER=list(THEMES)

def font(size,bold=False):
    p=Path(r'C:\Windows\Fonts\segoeuib.ttf' if bold else r'C:\Windows\Fonts\segoeui.ttf')
    try:return ImageFont.truetype(str(p),size*Q)
    except:return ImageFont.load_default()

def rgb(h): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))
def mix(a,b,t):
    a=rgb(a) if isinstance(a,str) else a; b=rgb(b) if isinstance(b,str) else b
    return tuple(round(a[i]*(1-t)+b[i]*t) for i in range(3))
def rect(tile): x,y=tile; return (x*TW,HUD+y*TH,(x+1)*TW-1,HUD+(y+1)*TH-1)
def seed(id,x,y): return sum(map(ord,id))*1009+x*9176+y*6113

def family(id):
    if id.startswith('OBJ_WATER_'): return 'water'
    if id in ('OBJ_PATH','OBJ_WOOD_PATH','OBJ_MOUNTAIN_PATH','OBJ_BRIDGE'): return 'path'
    if id.startswith('OBJ_WOOD_') or id in ('OBJ_TREE','OBJ_WATER_PLANT') or id.startswith('OBJ_SAND_PLANT_'): return 'forest'
    if id.startswith('OBJ_MOUNTAIN_'): return 'mountain'
    if id.startswith('OBJ_SAND_WALL'): return 'sandwall'
    if id.startswith('OBJ_WALL'): return 'wall'
    if id.startswith('OBJ_ROOF_'): return 'roof'
    if id.startswith('OBJ_DOOR#'): return 'door'
    if id.startswith('OBJ_SAND#') or id.startswith('OBJ_SAND_DECO_'): return 'deco'
    return 'prop'
def layer(id):
    if id.startswith('OBJ_ROOF_'):return 30
    if id=='OBJ_BRIDGE':return 20
    if family(id) in ('water','forest','mountain','wall','sandwall','path','deco'):return 0
    if id=='OBJ_ROBOT':return 11
    return 10

def ground(im,t):
    d=ImageDraw.Draw(im); c1=rgb(t['ground']); c2=rgb(t['ground2'])
    d.rectangle((0,HUD,W,H),fill=c1)
    rnd=random.Random(443)
    for _ in range(4300):
        x=rnd.randrange(W); y=rnd.randrange(HUD,H); r=rnd.choice((1,1,2))*Q
        col=mix(c1,c2,rnd.uniform(.08,.23)); d.ellipse((x,y,x+r,y+r),fill=col)

def hud(im,t):
    d=ImageDraw.Draw(im); d.rectangle((0,0,W,HUD),fill='#fffdf4')
    d.rectangle((0,0,265*Q,HUD),fill=mix(t['wall'][1],t['ground'],.35)); d.rectangle((1030*Q,0,W,HUD),fill=mix(t['wall'][1],t['ground'],.35))
    text=f"{t['title']}     Punkte 00000000    Leben 3"
    d.text((300*Q,1*Q),text,fill='#1d1b18',font=font(17,True))

def terrain_sets(room):
    fs={k:set() for k in ('water','forest','path','mountain','wall','sandwall')}
    for o in room['data']:
        f=family(o['id'])
        if f in fs: fs[f].add((o['x'],o['y']))
    return fs

def water(d,o,t,sets):
    x,y=o['x'],o['y']; a,b,c=map(rgb,t['water']); x0,y0,x1,y1=rect((x,y))
    for yy in range(y0,y1+1,4*Q):
        u=(yy-y0)/max(1,y1-y0); d.rectangle((x0,yy,x1,min(y1,yy+4*Q)),fill=mix(b,a,.25+.45*u))
    rnd=random.Random(seed(o['id'],x,y))
    if t['soft']:
        for i in range(5):
            yy=y0+(6+i*8)*Q; shift=rnd.randrange(-5,6)*Q
            d.arc((x0+shift,yy,x1+12*Q+shift,yy+8*Q),185,350,fill=mix(c,b,.15),width=Q)
    else:
        for yy in range(y0+5*Q,y1,7*Q):
            for xx in range(x0+((yy//Q)%9)*Q,x1,12*Q): d.line((xx,yy,xx+6*Q,yy),fill=c,width=Q)
    # Foam is part of the explicit edge water tile and derived from its absent neighbour.
    for dx,dy,edge in [(0,-1,'top'),(-1,0,'left'),(1,0,'right')]:
        if (x+dx,y+dy) not in sets['water']:
            if edge=='top':
                d.line((x0,y0+2*Q,x1,y0+2*Q),fill='#fff8dd',width=2*Q)
                for xx in range(x0,x1,9*Q): d.arc((xx,y0-2*Q,xx+10*Q,y0+7*Q),0,180,fill='#dfffe9',width=Q)
            elif edge=='left': d.line((x0+2*Q,y0,x0+2*Q,y1),fill='#e4ffe9',width=Q)
            else:d.line((x1-2*Q,y0,x1-2*Q,y1),fill='#e4ffe9',width=Q)

def forest(d,o,t,sets):
    x,y=o['x'],o['y']; x0,y0,x1,y1=rect((x,y)); dark,mid,light=map(rgb,t['forest']); rnd=random.Random(seed(o['id'],x,y))
    d.rectangle((x0,y0,x1,y1),fill=dark)
    if t['title'].startswith('Robot'):
        pixel_palette = [
            dark,
            mix(dark, mid, .45),
            mid,
            mix(mid, light, .4),
            light,
            mix(light, (255, 238, 112), .22),
        ]
        for yy in range(y0, y1, 8 * Q):
            for xx in range(x0, x1 + 8 * Q, 8 * Q):
                if xx <= x1:
                    color_index = ((xx - x0) // (8 * Q) + 2 * ((yy - y0) // (8 * Q))) % len(pixel_palette)
                    d.rectangle((xx, yy, min(x1, xx + 6 * Q), min(y1, yy + 6 * Q)), fill=pixel_palette[color_index])
    else:
        for _ in range(15 if t['soft'] else 20):
            cx=rnd.randint(x0-5*Q,x1+5*Q); cy=rnd.randint(y0-4*Q,y1+4*Q); rx=rnd.randint(4,10)*Q; ry=rnd.randint(3,7)*Q
            d.ellipse((cx-rx,cy-ry,cx+rx,cy+ry),fill=mid if rnd.random()<.72 else light)
            if t['soft']: d.arc((cx-rx,cy-ry,cx+rx,cy+ry),190,320,fill=mix(light,(255,245,180),.35),width=Q)
    if (x,y+1) not in sets['forest']:
        d.rectangle((x0,y1-3*Q,x1,y1),fill=mix(dark,(40,30,22),.35))
    if (x-1,y) not in sets['forest']: d.rectangle((x0,y0,x0+2*Q,y1),fill=mix(dark,(30,25,20),.3))
    if (x+1,y) not in sets['forest']: d.rectangle((x1-2*Q,y0,x1,y1),fill=mix(dark,(30,25,20),.3))

def path(d,o,t,sets):
    x,y=o['x'],o['y']; x0,y0,x1,y1=rect((x,y)); dark,mid,light=map(rgb,t['path']); rnd=random.Random(seed(o['id'],x,y))
    d.rectangle((x0,y0,x1,y1),fill=mid)
    if t['title'].startswith('Robot'):
        d.rectangle((x0,y0,x1,y0+3*Q),fill=light); d.rectangle((x0,y1-3*Q,x1,y1),fill=dark)
        for i in range(5):
            xx=x0+rnd.randrange(2,30)*Q; yy=y0+rnd.randrange(3,22)*Q; d.rectangle((xx,yy,xx+2*Q,yy+Q),fill=light)
    elif 'Marmor' in t['title']:
        d.line((x0,y0+TH//2,x1,y0+TH//2),fill=dark,width=Q); d.line((x0+TW//2,y0,x0+TW//2,y1),fill=dark,width=Q)
        d.line((x0+2*Q,y0+2*Q,x1-2*Q,y0+2*Q),fill=light,width=Q)
    elif 'Koloniale' in t['title']:
        for yy in range(y0+3*Q,y1,7*Q):
            off=(yy//Q%2)*5*Q
            for xx in range(x0-off,x1,10*Q): d.ellipse((xx,yy,xx+8*Q,yy+5*Q),outline=dark,width=Q)
    elif 'Jade' in t['title']:
        for yy in range(y0+8*Q,y1,12*Q): d.line((x0,yy,x1,yy),fill=dark,width=Q)
        d.polygon(((x0+TW//2,y0+4*Q),(x0+TW-5*Q,y0+TH//2),(x0+TW//2,y1-4*Q),(x0+5*Q,y0+TH//2)),outline=light)
    else:
        for _ in range(9):
            xx=x0+rnd.randrange(1,30)*Q; yy=y0+rnd.randrange(2,22)*Q; rr=rnd.randrange(1,3)*Q
            d.ellipse((xx-rr,yy-rr,xx+rr,yy+rr),fill=dark if rnd.random()<.45 else light)
    # contact edges live inside this path tile
    if (x-1,y) not in sets['path']: d.line((x0,y0,x0,y1),fill=dark,width=2*Q)
    if (x+1,y) not in sets['path']: d.line((x1,y0,x1,y1),fill=dark,width=2*Q)

def mountain(d,o,t):
    x,y=o['x'],o['y']; x0,y0,x1,y1=rect((x,y)); dark,mid,light=map(rgb,t['stone']); rnd=random.Random(seed(o['id'],x,y))
    for i in range(3):
        cx=x0+(6+i*10+rnd.randrange(-2,3))*Q; cy=y0+(15-rnd.randrange(0,8))*Q; rx=rnd.randrange(7,11)*Q; ry=rnd.randrange(8,14)*Q
        pts=[(cx-rx,cy+ry),(cx-rx*.65,cy-ry*.15),(cx,cy-ry),(cx+rx*.7,cy-ry*.1),(cx+rx,cy+ry)]
        d.polygon(pts,fill=mid,outline=dark)
        d.polygon(((cx-rx*.65,cy-ry*.15),(cx,cy-ry),(cx+rx*.12,cy-ry*.05),(cx-rx*.1,cy+ry*.35)),fill=light)

def wall(d,o,t,kind):
    x,y=o['x'],o['y']; x0,y0,x1,y1=rect((x,y)); dark,mid,light=map(rgb,t['wall'] if kind=='wall' else t['stone']); title=t['title']
    d.rectangle((x0+2*Q,y0+5*Q,x1-2*Q,y1-3*Q),fill=mid,outline=dark,width=Q)
    d.polygon(((x0+2*Q,y0+5*Q),(x0+7*Q,y0),(x1-3*Q,y0),(x1-2*Q,y0+5*Q)),fill=light)
    d.rectangle((x0+3*Q,y1-4*Q,x1-1*Q,y1),fill=mix(dark,(35,30,25),.35))
    if title.startswith('Robot'):
        for yy in (10,17):
            d.line((x0+3*Q,y0+yy*Q,x1-3*Q,y0+yy*Q),fill=dark,width=Q)
        for xx in (10,21): d.line((x0+xx*Q,y0+6*Q,x0+xx*Q,y1-4*Q),fill=dark,width=Q)
    elif 'Marmor' in title:
        d.line((x0+4*Q,y0+8*Q,x1-4*Q,y0+8*Q),fill=t['accent'],width=2*Q)
        for xx in (8,16,24): d.line((x0+xx*Q,y0+10*Q,x0+xx*Q,y1-5*Q),fill=mix(dark,light,.55),width=Q)
    elif 'Koloniale' in title:
        d.rectangle((x0+2*Q,y0+3*Q,x1-2*Q,y0+8*Q),fill=t['roof'])
        d.rectangle((x0+13*Q,y0+11*Q,x0+20*Q,y1-4*Q),fill=t['accent'])
    elif 'Jade' in title:
        d.line((x0+3*Q,y0+10*Q,x1-3*Q,y0+10*Q),fill=dark,width=Q)
        d.polygon(((x0+16*Q,y0+7*Q),(x0+22*Q,y0+13*Q),(x0+16*Q,y0+19*Q),(x0+10*Q,y0+13*Q)),outline=t['accent'],width=Q)
    else:
        for xx in (10,21): d.line((x0+xx*Q,y0+7*Q,x0+xx*Q,y1-5*Q),fill=mix(dark,mid,.4),width=Q)
        d.line((x0+3*Q,y0+14*Q,x1-3*Q,y0+14*Q),fill=mix(dark,mid,.4),width=Q)

def roof(d,o,t):
    x0,y0,x1,y1=rect((o['x'],o['y'])); dark=rgb(t['wall'][0]); roofc=rgb(t['roof'])
    d.polygon(((x0,y0+8*Q),(x0+5*Q,y0+2*Q),(x1-5*Q,y0+2*Q),(x1,y0+8*Q),(x1,y0+14*Q),(x0,y0+14*Q)),fill=roofc,outline=dark)
    if 'Marmor' in t['title']: d.line((x0,y0+10*Q,x1,y0+10*Q),fill='#f3eee0',width=2*Q)
    else:
        for xx in range(x0+3*Q,x1,7*Q): d.arc((xx,y0+5*Q,xx+8*Q,y0+13*Q),180,360,fill=mix(roofc,(255,230,175),.4),width=Q)

def plant(d,o,t):
    x0,y0,x1,y1=rect((o['x'],o['y'])); rnd=random.Random(seed(o['id'],o['x'],o['y'])); dark,mid,light=map(rgb,t['forest']); cx=(x0+x1)//2; base=y1-3*Q
    for ang in (-65,-35,0,35,65):
        length=rnd.randint(7,11)*Q; ex=cx+math.sin(math.radians(ang))*length; ey=base-math.cos(math.radians(ang))*length
        d.line((cx,base,ex,ey),fill=dark,width=2*Q); d.ellipse((ex-3*Q,ey-2*Q,ex+3*Q,ey+2*Q),fill=light if ang%2 else mid)

def prop(d,o,t):
    id=o['id']; x0,y0,x1,y1=rect((o['x'],o['y'])); cx=(x0+x1)//2; cy=(y0+y1)//2; shadow=mix(t['ground2'],(45,38,30),.35)
    d.ellipse((cx-7*Q,y1-5*Q,cx+8*Q,y1-2*Q),fill=shadow)
    if id=='OBJ_START_POSITION':
        d.ellipse((cx-4*Q,y0+3*Q,cx+4*Q,y0+11*Q),fill='#d89859',outline='#24343a'); d.rectangle((cx-5*Q,y0+11*Q,cx+5*Q,y0+20*Q),fill='#16859a',outline='#24343a'); d.line((cx-3*Q,y0+20*Q,cx-4*Q,y1-2*Q),fill='#24343a',width=2*Q); d.line((cx+3*Q,y0+20*Q,cx+4*Q,y1-2*Q),fill='#24343a',width=2*Q)
    elif id=='OBJ_GOLD': d.ellipse((cx-8*Q,cy-3*Q,cx+8*Q,cy+5*Q),fill='#ffd941',outline='#a76b0b',width=Q); d.line((cx-5*Q,cy,cx+5*Q,cy),fill='#fff0a1',width=Q)
    elif id in ('OBJ_BANK','OBJ_NOTICE'):
        col='#7a4d2a' if id=='OBJ_BANK' else '#ece1bd'; d.rectangle((cx-9*Q,cy-5*Q,cx+9*Q,cy+6*Q),fill=col,outline='#3f3227',width=Q); d.line((cx-7*Q,cy-1*Q,cx+7*Q,cy-1*Q),fill='#b98a54',width=Q)
    elif id.startswith('OBJ_KEY#'):
        d.ellipse((cx-9*Q,cy-5*Q,cx-1*Q,cy+3*Q),outline='#ffe34a',width=3*Q); d.line((cx-1*Q,cy-1*Q,cx+10*Q,cy+7*Q),fill='#ffe34a',width=3*Q)
    elif id=='OBJ_ROBOT':
        d.rectangle((cx-7*Q,cy-7*Q,cx+7*Q,cy+7*Q),fill='#546477',outline='#1b2530',width=2*Q); d.ellipse((cx-4*Q,cy-3*Q,cx-1*Q,cy),fill='#ffcf3d'); d.ellipse((cx+1*Q,cy-3*Q,cx+4*Q,cy),fill='#ffcf3d'); d.line((cx,cy-7*Q,cx+4*Q,cy-12*Q),fill='#1b2530',width=Q)
    elif id=='OBJ_BRIDGE':
        d.rectangle((x0+6*Q,y0,x1-6*Q,y1),fill='#8c633c',outline='#4c3524');
        for yy in range(y0+3*Q,y1,6*Q): d.line((x0+7*Q,yy,x1-7*Q,yy),fill='#d1a061',width=Q)
    elif id=='OBJ_STAIRS_DOWN':
        for i in range(5): d.rectangle((x0+(5+i*2)*Q,y0+(4+i*3)*Q,x1-(5+i*2)*Q,y0+(7+i*3)*Q),fill=mix(t['stone'][1],t['stone'][0],i/6))
    elif id=='OBJ_GRATE':
        d.rectangle((cx-8*Q,cy-7*Q,cx+8*Q,cy+7*Q),fill='#5a6261',outline='#202727');
        for xx in range(cx-5*Q,cx+7*Q,4*Q): d.line((xx,cy-6*Q,xx,cy+6*Q),fill='#1d2424',width=Q)
    elif id=='OBJ_WATER_PLANT':
        d.ellipse((cx-9*Q,cy-6*Q,cx+7*Q,cy+6*Q),fill='#4e9b52',outline='#1e6434'); d.polygon(((cx,cy),(cx+8*Q,cy-7*Q),(cx+7*Q,cy+2*Q)),fill=t['water'][1])
    else:
        d.ellipse((cx-7*Q,cy-7*Q,cx+7*Q,cy+7*Q),fill=t['accent'],outline='#34322c',width=Q)

def render(room,name):
    t=THEMES[name]; im=Image.new('RGB',(W,H),t['ground']); ground(im,t); hud(im,t); d=ImageDraw.Draw(im); sets=terrain_sets(room)
    for idx,o in sorted(enumerate(room['data']),key=lambda z:(layer(z[1]['id']),z[0])):
        f=family(o['id'])
        if f=='water': water(d,o,t,sets)
        elif f=='forest':
            if o['id'].startswith('OBJ_SAND_PLANT_') or o['id']=='OBJ_TREE': plant(d,o,t)
            else: forest(d,o,t,sets)
        elif f=='path':
            if o['id']=='OBJ_BRIDGE': prop(d,o,t)
            else: path(d,o,t,sets)
        elif f=='mountain': mountain(d,o,t)
        elif f in ('wall','sandwall'): wall(d,o,t,f)
        elif f=='roof': roof(d,o,t)
        elif f=='door':
            wall(d,o,t,'wall'); x0,y0,x1,y1=rect((o['x'],o['y'])); d.rounded_rectangle((x0+9*Q,y0+7*Q,x1-9*Q,y1),radius=5*Q,fill='#46301f',outline=t['accent'],width=Q)
        elif f=='deco':
            x0,y0,x1,y1=rect((o['x'],o['y'])); d.ellipse((x0+10*Q,y0+14*Q,x0+18*Q,y0+20*Q),fill=t['stone'][1],outline=t['stone'][0])
        else: prop(d,o,t)
    return im.resize((1280,696),Image.Resampling.NEAREST if name=='robot3-hd' else Image.Resampling.LANCZOS)

def provenance(room,out):
    cols={'water':'#1689ae','forest':'#357a45','path':'#e1c24c','mountain':'#777777','wall':'#b9573f','sandwall':'#d39650','roof':'#7e4fa0','door':'#e58a35','deco':'#c5a06a','prop':'#efd64b'}
    im=Image.new('RGB',(1280,696),'#ead9aa'); d=ImageDraw.Draw(im); d.rectangle((0,0,1280,24),fill='white'); d.text((12,2),'PROVENIENZ: jede farbige Zelle stammt aus mockup-room.json',font=font(9,True),fill='#111')
    for i,o in enumerate(room['data']):
        x=o['x']*32;y=24+o['y']*24; d.rectangle((x,y,x+31,y+23),fill=cols[family(o['id'])],outline='#222')
        if i%31==0:d.text((x+2,y+3),str(i),font=font(5),fill='white')
    for x in range(41):d.line((x*32,24,x*32,696),fill='#111')
    for y in range(29):d.line((0,24+y*24,1280,24+y*24),fill='#111')
    im.save(out,optimize=True)

def board(images,out,count):
    b=Image.new('RGB',(1920,1450),'#10231e');d=ImageDraw.Draw(b);d.text((45,26),'5 kreative, streng rooms.json-basierte Richtungen',font=font(21,True),fill='#fff0c5');d.text((45,80),f'Identische {count} Objekte und Positionen · komplett neue pro-ID-Grafiken',font=font(10),fill='#bed2c6')
    pos=[(40,120),(650,120),(1260,120),(350,765),(960,765)]
    notes={'robot3-hd':'Klares Retro-HD · Tier A · minimale Last','sunny-ruins':'Warme Illustration · Tier A · minimale Last','aegean-marble':'Marmor und Oliven · Tier A · minimale Last','colonial-tropics':'Putz und Terrakotta · Tier A · minimale Last','jade-jungle':'Jade und dichter Wald · Tier A · minimale Last'}
    for (name,im),(x,y) in zip(images.items(),pos):
        d.rounded_rectangle((x,y,x+570,y+585),18,fill='#20372f',outline='#55796a',width=2); thumb=im.resize((546,380),Image.Resampling.LANCZOS); b.paste(thumb,(x+12,y+12)); d.text((x+18,y+416),THEMES[name]['title'],font=font(14,True),fill='#ffd36b');d.text((x+18,y+464),notes[name],font=font(9),fill='#e7efe9');d.text((x+18,y+500),'Gleiche Room-Geometrie, eigene Spritefamilien.',font=font(8),fill='#bdcec5')
    b.save(out,optimize=True)

def main():
    fixture=Path(sys.argv[1]); out=Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True); room=json.loads(fixture.read_text(encoding='utf8'))['room']; images={}
    for name in ORDER:
        images[name]=render(room,name); images[name].save(out/f'{name}.png',optimize=True); print('rendered',name)
    provenance(room,out/'provenance-grid.png'); board(images,out/'00-vergleich-kreativ.png',len(room['data']))
if __name__=='__main__':main()
