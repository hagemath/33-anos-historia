#!/usr/bin/env python3
"""Gera as imagens do site: uma placa ilustrada por era + capa estratigráfica."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import math, os

OUT = "/home/claude/projeto/assets/img"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1848)

# ---------------------------------------------------------------- utilidades
def fbm(w, h, octaves=6, base=4, gain=0.5, seed=0):
    """Ruído fractal (soma de oitavas de ruído suavizado)."""
    r = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0.0
    for o in range(octaves):
        n = base * 2**o
        g = r.random((max(2, int(n*h/w)+1), max(2, n+1))).astype(np.float32)
        img = Image.fromarray((g*255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out += np.asarray(img, np.float32)/255.0 * amp
        tot += amp; amp *= gain
    return out/tot

def duotone(mask, c_lo, c_hi):
    """Mapeia um campo 0..1 em uma rampa entre duas cores."""
    m = np.clip(mask, 0, 1)[..., None]
    lo = np.array(c_lo, np.float32); hi = np.array(c_hi, np.float32)
    return (lo*(1-m) + hi*m).astype(np.uint8)

def vignette(w, h, cx=.5, cy=.5, r=.85, strength=.55):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((x/w-cx)*1.0)**2 + ((y/h-cy)*(h/w))**2)
    v = np.clip(1 - (d/(r*0.6))**2 * strength, 0, 1)
    return v

def grain(img, amount=13, seed=0):
    r = np.random.default_rng(seed)
    a = np.asarray(img, np.int16)
    n = r.normal(0, amount, a.shape[:2])[..., None]
    return Image.fromarray(np.clip(a+n, 0, 255).astype(np.uint8))

def paper(img, seed=1):
    """Textura sutil de papel/parede."""
    w, h = img.size
    t = fbm(w, h, 5, 3, .55, seed)
    t = (t-t.min())/(t.max()-t.min())
    a = np.asarray(img, np.float32)
    a *= (0.90 + 0.20*t)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def save(img, name):
    p = os.path.join(OUT, name)
    img.convert("RGB").save(p, "PNG", optimize=True)
    print(f"  {name}  {os.path.getsize(p)//1024} KB  {img.size[0]}x{img.size[1]}")

W, H = 1400, 900

# =========================================================== 1. PALEOLÍTICO
def paleolitico():
    rock = fbm(W, H, 7, 5, .58, 11)
    rock = (rock - rock.min())/(rock.max()-rock.min())
    crack = fbm(W, H, 4, 14, .5, 12)
    rock = np.clip(rock*0.82 + (np.abs(crack-0.5)*1.5)*0.28, 0, 1)
    rock *= vignette(W, H, .42, .55, .95, .75)
    base = duotone(rock, (26, 20, 17), (196, 122, 44))
    img = Image.fromarray(base).convert("RGBA")

    ov = Image.new("RGBA", (W, H), (0,0,0,0)); d = ImageDraw.Draw(ov)
    OCRE = (214, 138, 58, 235); CARV = (34, 26, 22, 225); GIZ = (232, 222, 205, 210)

    def mao(cx, cy, s, cor, ang=0):
        """Estêncil de mão em negativo: halo pigmentado + palma vazada."""
        halo = Image.new("RGBA", (W, H), (0,0,0,0)); hd = ImageDraw.Draw(halo)
        hd.ellipse([cx-s*1.5, cy-s*1.7, cx+s*1.5, cy+s*1.8], fill=cor)
        halo = halo.filter(ImageFilter.GaussianBlur(s*0.42))
        cut = Image.new("L", (W, H), 0); cd = ImageDraw.Draw(cut)
        cd.ellipse([cx-s*.62, cy-s*.30, cx+s*.62, cy+s*1.05], fill=255)
        for i, (a, ln) in enumerate([(-72,1.30),(-40,1.55),(-8,1.62),(22,1.45),(64,1.05)]):
            a = math.radians(a+ang)
            ex, ey = cx+math.sin(a)*s*ln, cy-math.cos(a)*s*ln
            cd.line([cx+math.sin(a)*s*.2, cy-math.cos(a)*s*.2, ex, ey],
                    fill=255, width=int(s*(.30 if i else .26)))
            cd.ellipse([ex-s*.15, ey-s*.15, ex+s*.15, ey+s*.15], fill=255)
        cut = cut.filter(ImageFilter.GaussianBlur(s*0.05))
        halo.putalpha(ImageChops.subtract(halo.getchannel("A"), cut))
        ov.alpha_composite(halo)

    for cx, cy, s, c, a in [(190,470,64,OCRE,-8),(300,560,52,GIZ,14),(128,640,44,OCRE,26),
                            (268,392,38,OCRE,-24),(1268,300,48,GIZ,10)]:
        mao(cx, cy, s, c, a)

    def bisao(x, y, k, cor, w=7):
        """Silhueta de bisão em traço contínuo."""
        p = [(0,0),(.10,-.20),(.26,-.30),(.46,-.31),(.66,-.24),(.84,-.26),(.98,-.16),
             (1.02,-.02),(.96,.10),(.86,.06),(.74,.12),(.62,.10),(.50,.14),(.34,.12),
             (.20,.16),(.08,.10),(0,0)]
        d.line([(x+a*k, y+b*k) for a,b in p], fill=cor, width=w, joint="curve")
        for fx, fy, dy in [(.14,.12,.34),(.26,.16,.30),(.72,.11,.32),(.86,.06,.36)]:
            d.line([(x+fx*k, y+fy*k), (x+(fx-.02)*k, y+(fy+dy)*k)], fill=cor, width=int(w*.8))
        d.line([(x+.06*k, y-.16*k), (x-.10*k, y-.30*k)], fill=cor, width=int(w*.9))
        d.line([(x+.02*k, y-.20*k), (x-.14*k, y-.20*k)], fill=cor, width=int(w*.9))

    def cavalo(x, y, k, cor, w=6):
        p = [(0,0),(.12,-.16),(.30,-.22),(.52,-.22),(.70,-.16),(.86,-.20),(.96,-.10),
             (.94,.02),(.84,.02),(.70,.10),(.54,.08),(.38,.12),(.22,.10),(.08,.08),(0,0)]
        d.line([(x+a*k, y+b*k) for a,b in p], fill=cor, width=w, joint="curve")
        for fx, fy in [(.16,.09),(.30,.11),(.62,.09),(.80,.02)]:
            d.line([(x+fx*k, y+fy*k), (x+(fx-.03)*k, y+(fy+.30)*k)], fill=cor, width=int(w*.8))
        d.line([(x+.90*k, y-.18*k), (x+1.00*k, y-.34*k)], fill=cor, width=int(w*.8))

    bisao(470, 400, 330, OCRE, 8)
    bisao(760, 640, 250, CARV, 7)
    cavalo(880, 330, 300, GIZ, 6)
    cavalo(1080, 560, 230, OCRE, 6)

    for i in range(46):
        a = rng.uniform(0, 6.283); r_ = rng.uniform(20, 300)
        x = 1180 + math.cos(a)*r_; y = 700 + math.sin(a)*r_*.45
        s = rng.uniform(3, 7)
        d.ellipse([x-s, y-s, x+s, y+s], fill=(214,138,58, int(rng.uniform(120,235))))

    img.alpha_composite(ov)
    img = img.convert("RGB").filter(ImageFilter.SMOOTH)
    return grain(paper(img, 3), 11, 4)

# =========================================================== 2. NEOLÍTICO
def neolitico():
    soil = fbm(W, H, 6, 6, .55, 21)
    soil = (soil-soil.min())/(soil.max()-soil.min())
    img = Image.fromarray(duotone(soil*.5+.25, (42,48,36), (120,138,86))).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0,0,0,0)); d = ImageDraw.Draw(ov)

    # terraços: faixas curvas de cultivo, tons alternados
    verdes = [(58,104,72),(84,132,84),(112,152,88),(140,168,96),(74,118,76),(96,140,86)]
    for i in range(26):
        t = i/26
        y0 = 240 + t*760
        amp = 46 + 30*math.sin(i*.7)
        pts = []
        for x in range(-40, W+41, 14):
            yy = y0 + math.sin(x/300 + i*.42)*amp + math.sin(x/97 + i)*9
            pts.append((x, yy))
        c = verdes[i % len(verdes)]
        d.line(pts, fill=(*c, 236), width=int(20 + 16*t), joint="curve")
        d.line([(x, y+int(10+8*t)) for x, y in pts], fill=(30,40,30,70), width=3, joint="curve")

    # rio
    riv = [(x, 300 + math.sin(x/210)*120 + x*0.13) for x in range(-30, W+31, 12)]
    d.line(riv, fill=(96,150,164,215), width=26, joint="curve")
    d.line(riv, fill=(150,196,204,150), width=9, joint="curve")

    # sol
    sx, sy = 1160, 170
    glow = Image.new("RGBA", (W, H), (0,0,0,0)); gd = ImageDraw.Draw(glow)
    gd.ellipse([sx-190, sy-190, sx+190, sy+190], fill=(232,206,128,120))
    ov.alpha_composite(glow.filter(ImageFilter.GaussianBlur(70)))
    d.ellipse([sx-72, sy-72, sx+72, sy+72], outline=(240,224,168,240), width=6)
    for k in range(20):
        a = k*math.pi/10
        d.line([sx+math.cos(a)*92, sy+math.sin(a)*92, sx+math.cos(a)*(120+18*(k%2)),
                sy+math.sin(a)*(120+18*(k%2))], fill=(240,224,168,190), width=4)

    # aldeia: casas de planta retangular com telhado triangular
    def casa(x, y, w_, h_, c=(226,216,196,240)):
        d.polygon([(x,y),(x+w_,y),(x+w_,y+h_),(x,y+h_)], outline=c, width=4)
        d.polygon([(x-w_*.16,y),(x+w_*.5,y-h_*.72),(x+w_*1.16,y)], outline=c, width=4)
    for x, y, s in [(210,470,86),(320,510,66),(150,560,58),(392,452,52),(258,592,72)]:
        casa(x, y, s, int(s*.72))
    # cercado
    d.ellipse([120,430,470,660], outline=(226,216,196,120), width=3)

    # espigas
    for x, y, s in [(760,720,54),(830,760,46),(700,790,50),(900,700,42),(980,760,48),(1060,820,44)]:
        d.line([(x,y),(x,y-s)], fill=(226,214,150,235), width=4)
        for k in range(5):
            yy = y-s*(.35+.14*k)
            d.line([(x,yy),(x-s*.26,yy-s*.16)], fill=(226,214,150,225), width=3)
            d.line([(x,yy),(x+s*.26,yy-s*.16)], fill=(226,214,150,225), width=3)

    img.alpha_composite(ov)
    a = np.asarray(img.convert("RGB"), np.float32) * vignette(W,H,.5,.55,1.15,.42)[...,None]
    return grain(paper(Image.fromarray(np.clip(a,0,255).astype(np.uint8)), 7), 9, 8)

# =========================================================== 3. IDADE ANTIGA
def antiga():
    sky = np.linspace(0, 1, H, dtype=np.float32)[:, None].repeat(W, 1)
    base = duotone(1-sky*.85, (58,24,20), (206,102,62))
    img = Image.fromarray(base).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0,0,0,0)); d = ImageDraw.Draw(ov)

    # disco solar
    d.ellipse([560,120,900,460], fill=(236,182,108,205))
    ov = ov.filter(ImageFilter.GaussianBlur(2)); d = ImageDraw.Draw(ov)
    d.ellipse([560,120,900,460], outline=(250,222,176,230), width=5)

    AREIA = (238,214,178,242); ESCURO = (44,20,18,255)
    # zigurate em degraus
    bx, by, bw = 300, 780, 640
    for i in range(6):
        w_ = bw*(1-i*.145); h_ = 62
        x0 = bx + (bw-w_)/2; y0 = by - i*h_
        d.polygon([(x0,y0),(x0+w_,y0),(x0+w_-14,y0-h_),(x0+14,y0-h_)], fill=(*ESCURO[:3],252))
        d.line([(x0,y0),(x0+w_,y0)], fill=AREIA, width=3)
        d.line([(x0+14,y0-h_),(x0+w_-14,y0-h_)], fill=(*AREIA[:3],150), width=2)
    # rampa central
    d.polygon([(bx+bw/2-38,by),(bx+bw/2+38,by),(bx+bw/2+22,by-6*62),(bx+bw/2-22,by-6*62)],
              outline=AREIA, width=3)
    # templo no topo
    tx, ty = bx+bw/2, by-6*62
    d.polygon([(tx-56,ty),(tx+56,ty),(tx+56,ty-58),(tx-56,ty-58)], fill=(*ESCURO[:3],252), outline=AREIA, width=3)

    # colunata à direita
    cx0, cy0, ch = 1010, 800, 250
    for i in range(6):
        x = cx0 + i*62
        d.line([(x,cy0),(x,cy0-ch)], fill=AREIA, width=13)
        d.ellipse([x-15,cy0-ch-13,x+15,cy0-ch+7], outline=AREIA, width=3)
    d.line([(cx0-26,cy0-ch-18),(cx0+6*62-6,cy0-ch-18)], fill=AREIA, width=9)
    d.polygon([(cx0-30,cy0-ch-24),(cx0+3*62-16,cy0-ch-96),(cx0+6*62-2,cy0-ch-24)],
              outline=AREIA, width=5)
    d.line([(cx0-40,cy0),(cx0+6*62+8,cy0)], fill=AREIA, width=7)

    # tabuleta cuneiforme
    tx0, ty0 = 78, 150
    d.rounded_rectangle([tx0,ty0,tx0+250,ty0+330], 14, fill=(226,196,158,235))
    for r in range(9):
        for c in range(6):
            if rng.random() < .78:
                x = tx0+26+c*36; y = ty0+30+r*35
                d.line([(x,y),(x+13,y)], fill=(72,38,28,235), width=4)
                d.line([(x+13,y),(x+5,y+9)], fill=(72,38,28,235), width=3)
                if rng.random()<.5: d.line([(x+13,y),(x+5,y-9)], fill=(72,38,28,235), width=3)

    # estrelas
    for _ in range(60):
        x, y = rng.uniform(0,W), rng.uniform(0,380)
        s = rng.uniform(1.2,3.0)
        d.ellipse([x-s,y-s,x+s,y+s], fill=(250,232,200, int(rng.uniform(80,210))))

    d.line([(0,800),(W,800)], fill=(*AREIA[:3],110), width=3)
    img.alpha_composite(ov)
    return grain(paper(img.convert("RGB"), 13), 10, 14)

# =========================================================== 4. IDADE MÉDIA
def media():
    g = fbm(W, H, 5, 4, .55, 31)
    g = (g-g.min())/(g.max()-g.min())
    img = Image.fromarray(duotone(g*.35+.06, (10,14,38), (52,74,150))).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0,0,0,0)); d = ImageDraw.Draw(ov)
    OURO = (222,178,92); AZUL = (110,148,232); RUBI = (196,74,72); VERDE=(86,158,124)

    # arco ogival: pilares + dois arcos de raio 2r que se encontram no ápice
    def arco(cx, base_y, w_, h_, cor, wd=6):
        r = w_/2; ys = base_y - h_          # linha de imposta
        d.line([(cx-r,base_y),(cx-r,ys)], fill=cor, width=wd)
        d.line([(cx+r,base_y),(cx+r,ys)], fill=cor, width=wd)
        # curva esquerda: centro em (cx+r, ys), raio 2r, de 180° a 240°
        d.arc([cx-r, ys-2*r, cx+3*r, ys+2*r], 180, 240, fill=cor, width=wd)
        # curva direita: centro em (cx-r, ys), raio 2r, de 300° a 360°
        d.arc([cx-3*r, ys-2*r, cx+r, ys+2*r], 300, 360, fill=cor, width=wd)

    arco(700, 860, 560, 330, (*OURO,225), 7)
    arco(700, 860, 400, 240, (*AZUL,120), 4)
    arco(240, 870, 250, 210, (*OURO,150), 5)
    arco(1160, 870, 250, 210, (*OURO,150), 5)

    # rosácea
    cx, cy, R = 700, 380, 250
    glow = Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glow)
    gd.ellipse([cx-R-70,cy-R-70,cx+R+70,cy+R+70], fill=(90,120,220,90))
    ov.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))
    for rr, wd in [(R,7),(R*.80,3),(R*.50,3),(R*.20,4)]:
        d.ellipse([cx-rr,cy-rr,cx+rr,cy+rr], outline=(*OURO,235), width=wd)
    for k in range(16):
        a = k*math.pi/8
        d.line([cx+math.cos(a)*R*.20, cy+math.sin(a)*R*.20,
                cx+math.cos(a)*R, cy+math.sin(a)*R], fill=(*OURO,200), width=4)
    # vitrais: pétalas coloridas entre raios
    cores = [RUBI, AZUL, VERDE, OURO]
    for k in range(16):
        a = (k+.5)*math.pi/8
        for j,(r0,r1) in enumerate([(R*.22,R*.48),(R*.52,R*.78)]):
            c = cores[(k+j) % 4]
            px = cx+math.cos(a)*(r0+r1)/2; py = cy+math.sin(a)*(r0+r1)/2
            s = (r1-r0)*.42
            d.ellipse([px-s,py-s,px+s,py+s], fill=(*c,175))
    for k in range(8):
        a = k*math.pi/4
        px = cx+math.cos(a)*R*.90; py = cy+math.sin(a)*R*.90
        d.ellipse([px-24,py-24,px+24,py+24], fill=(*cores[k%4],190), outline=(*OURO,220), width=3)
    d.ellipse([cx-R*.13,cy-R*.13,cx+R*.13,cy+R*.13], fill=(*OURO,235))

    # estrelas e pináculo
    for _ in range(90):
        x,y = rng.uniform(0,W), rng.uniform(0,H)
        s = rng.uniform(1,2.6)
        d.ellipse([x-s,y-s,x+s,y+s], fill=(222,232,255,int(rng.uniform(50,160))))
    d.line([(700,100),(700,40)], fill=(*OURO,220), width=5)
    d.line([(672,62),(728,62)], fill=(*OURO,220), width=5)
    d.line([(0,880),(W,880)], fill=(*OURO,110), width=3)

    img.alpha_composite(ov)
    return grain(paper(img.convert("RGB"), 17), 9, 18)

# =========================================================== 5. IDADE MODERNA
def moderna():
    g = fbm(W, H, 6, 5, .58, 41)
    g = (g-g.min())/(g.max()-g.min())
    img = Image.fromarray(duotone(g*.55+.30, (58,36,74), (226,204,168))).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0,0,0,0)); d = ImageDraw.Draw(ov)
    TINTA = (62,34,72); ROXO = (128,72,158); VERM = (168,58,60)

    # rede de linhas de rumo (carta portulana)
    rosas = [(300,300),(1080,250),(700,650),(180,760),(1230,720)]
    for rx, ry in rosas:
        for k in range(32):
            a = k*math.pi/16
            d.line([rx, ry, rx+math.cos(a)*1700, ry+math.sin(a)*1700],
                   fill=(*TINTA, 46 if k%2 else 66), width=1)
    for rx, ry in rosas:
        d.ellipse([rx-40,ry-40,rx+40,ry+40], outline=(*TINTA,150), width=2)
        for k in range(16):
            a = k*math.pi/8
            c = VERM if k%4==0 else ROXO
            d.polygon([(rx+math.cos(a)*46, ry+math.sin(a)*46),
                       (rx+math.cos(a+.2)*13, ry+math.sin(a+.2)*13),
                       (rx+math.cos(a-.2)*13, ry+math.sin(a-.2)*13)], fill=(*c,190))

    # costa estilizada
    coast = [(x, 470 + math.sin(x/160)*70 + math.sin(x/47)*22) for x in range(-20, W+21, 8)]
    d.line(coast, fill=(*TINTA,200), width=5, joint="curve")
    for i in range(0, len(coast)-1, 5):
        x, y = coast[i]
        d.line([(x,y),(x-6,y+18)], fill=(*TINTA,110), width=2)

    # caravela
    sx, sy, k = 700, 700, 1.0
    d.polygon([(sx-150,sy),(sx+150,sy),(sx+108,sy+54),(sx-112,sy+54)], fill=(*TINTA,238))
    d.line([(sx-150,sy),(sx+150,sy)], fill=(240,228,206,220), width=4)
    d.line([(sx-20,sy),(sx-20,sy-260)], fill=(*TINTA,238), width=8)
    d.line([(sx+78,sy),(sx+78,sy-170)], fill=(*TINTA,238), width=6)
    for my, mw, mh in [(sy-250,86,96),(sy-146,104,86)]:
        d.polygon([(sx-20,my),(sx-20-mw,my+mh*.45),(sx-20,my+mh)], fill=(236,222,198,242))
        d.polygon([(sx-20,my),(sx-20+mw,my+mh*.45),(sx-20,my+mh)], fill=(214,198,176,242))
    d.polygon([(sx+78,sy-160),(sx+78+70,sy-116),(sx+78,sy-72)], fill=(236,222,198,242))
    d.polygon([(sx-20,sy-268),(sx+52,sy-252),(sx-20,sy-236)], fill=(*VERM,235))

    # estrelas / constelação
    pts=[]
    for _ in range(9):
        pts.append((rng.uniform(880,1340), rng.uniform(80,300)))
    for i in range(len(pts)-1):
        d.line([pts[i],pts[i+1]], fill=(*TINTA,90), width=1)
    for x,y in pts:
        d.ellipse([x-5,y-5,x+5,y+5], fill=(*ROXO,225))
    # escala/compasso
    d.line([(90,120),(390,120)], fill=(*TINTA,190), width=3)
    for i in range(7):
        x = 90+i*50
        d.line([(x,112),(x,128)], fill=(*TINTA,190), width=3)

    img.alpha_composite(ov)
    a = np.asarray(img.convert("RGB"), np.float32)*vignette(W,H,.5,.5,1.2,.34)[...,None]
    return grain(paper(Image.fromarray(np.clip(a,0,255).astype(np.uint8)),23), 10, 24)

# =========================================================== 6. CONTEMPORÂNEA
def contemporanea():
    g = np.linspace(0,1,H,dtype=np.float32)[:,None].repeat(W,1)
    n = fbm(W,H,5,6,.5,51); n=(n-n.min())/(n.max()-n.min())
    img = Image.fromarray(duotone(g*.30+n*.22+.05, (8,20,26), (28,112,132))).convert("RGBA")
    ov = Image.new("RGBA",(W,H),(0,0,0,0)); d = ImageDraw.Draw(ov)
    CIANO=(96,214,232); CLARO=(226,244,248); LARANJA=(238,150,86)

    # trilhas de circuito
    for _ in range(46):
        x, y = rng.uniform(0,W), rng.uniform(0,H)
        pts=[(x,y)]
        for _ in range(rng.integers(2,6)):
            step = rng.uniform(50,190)
            if rng.random()<.5: x += step*rng.choice([-1,1])
            else: y += step*rng.choice([-1,1])
            pts.append((x,y))
        d.line(pts, fill=(*CIANO, int(rng.uniform(40,110))), width=2)
        d.ellipse([x-4,y-4,x+4,y+4], fill=(*CIANO,150))

    # globo + órbitas
    cx, cy, R = 700, 420, 210
    glow = Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glow)
    gd.ellipse([cx-R-90,cy-R-90,cx+R+90,cy+R+90], fill=(60,180,210,105))
    ov.alpha_composite(glow.filter(ImageFilter.GaussianBlur(70)))
    d.ellipse([cx-R,cy-R,cx+R,cy+R], outline=(*CLARO,235), width=5)
    for k in range(1,5):
        rr = R*math.cos(k*math.pi/10)
        d.ellipse([cx-R,cy-rr,cx+R,cy+rr], outline=(*CIANO,120), width=2)
        d.ellipse([cx-rr,cy-R,cx+rr,cy+R], outline=(*CIANO,120), width=2)
    for i,(rx,ry,rot) in enumerate([(370,120,0),(330,105,32),(400,140,-26)]):
        orb = Image.new("RGBA",(W,H),(0,0,0,0)); od=ImageDraw.Draw(orb)
        od.ellipse([cx-rx,cy-ry,cx+rx,cy+ry], outline=(*CIANO,150), width=2)
        ov.alpha_composite(orb.rotate(rot, center=(cx,cy), resample=Image.BICUBIC))
        a = math.radians([20,150,265][i])
        px = cx+math.cos(a)*rx*math.cos(math.radians(rot))-math.sin(a)*ry*math.sin(math.radians(rot))
        py = cy+math.cos(a)*rx*math.sin(math.radians(rot))+math.sin(a)*ry*math.cos(math.radians(rot))
        d.ellipse([px-7,py-7,px+7,py+7], fill=(*LARANJA,240))

    # skyline
    x = -30
    while x < W+30:
        w_ = rng.uniform(34,80); h_ = rng.uniform(60,290)
        d.rectangle([x, H-h_, x+w_, H], fill=(10,26,32,236), outline=(*CIANO,110), width=2)
        for r in range(int(h_//34)):
            for c in range(int(w_//22)):
                if rng.random()<.42:
                    wx = x+8+c*22; wy = H-h_+14+r*34
                    d.rectangle([wx,wy,wx+9,wy+13], fill=(*CIANO,int(rng.uniform(90,215))))
        x += w_ + rng.uniform(8,26)

    img.alpha_composite(ov)
    return grain(img.convert("RGB"), 8, 55)

# =========================================================== CAPA (estratigrafia)
def capa():
    CW, CH = 2200, 1100
    eras = [("paleo",(178,107,24),99.700),("neo",(44,122,85),0.152),("antiga",(178,58,34),0.121),
            ("media",(43,79,168),0.030),("moderna",(122,59,143),0.010),("contemp",(18,112,127),0.007)]
    img = Image.new("RGB",(CW,CH),(255,255,255))
    a = np.asarray(img, np.float32)
    y = 0
    for name,(r,g,b),share in eras:
        h = max(6, int(CH*share/100.0))
        if name=="paleo": h = CH - 6*5 - 40
        y2 = min(CH, y+h)
        band = fbm(CW, max(2,y2-y), 6, 7, .58, hash(name)%1000)
        band = (band-band.min())/(band.max()-band.min()+1e-6)
        strata = np.zeros_like(band)
        for i in range(band.shape[0]):
            strata[i] = band[i]*0.55 + 0.45*(0.5+0.5*math.sin(i*0.11 + i*i*1e-5))
        col = duotone(strata*0.55+0.30, (max(0,r-70),max(0,g-60),max(0,b-55)),
                      (min(255,r+62),min(255,g+58),min(255,b+56)))
        a[y:y2] = col
        y = y2
    img = Image.fromarray(np.clip(a,0,255).astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")
    # linhas de contato entre camadas
    y = 0
    for name,_,share in eras:
        h = max(6,int(CH*share/100.0))
        if name=="paleo": h = CH-6*5-40
        y += h
        if y < CH: d.line([(0,y),(CW,y)], fill=(255,255,255,150), width=2)
    # núcleo de sondagem: cilindro vertical claro
    d.rectangle([CW-360, 0, CW-120, CH], fill=(255,255,255,26), outline=(255,255,255,110), width=3)
    for k in range(0, CH, 40):
        d.line([(CW-360,k),(CW-340,k)], fill=(255,255,255,90), width=2)
    return grain(img, 9, 77)

# =========================================================== EXECUÇÃO
if __name__ == "__main__":
    print("gerando placas das eras...")
    for fn, name in [(paleolitico,"era-paleo.png"), (neolitico,"era-neo.png"),
                     (antiga,"era-antiga.png"), (media,"era-media.png"),
                     (moderna,"era-moderna.png"), (contemporanea,"era-contemp.png")]:
        save(fn(), name)
    print("gerando capa...")
    save(capa(), "capa.png")
    print("gerando miniaturas...")
    for n in ["era-paleo","era-neo","era-antiga","era-media","era-moderna","era-contemp"]:
        im = Image.open(f"{OUT}/{n}.png"); im.thumbnail((560,560), Image.LANCZOS)
        save(im, f"{n}-min.png")
