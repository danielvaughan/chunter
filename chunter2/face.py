"""face.py: Chunter as a little robot, 8 cells by 9 at the top right of the screen. Drawn by code on the Spectrum's own grid:
eyes, brows, mouth, light and grille are cells of their own, so the tape only has to change a few bytes. Writes robot.png
and the frames sheet, and face.inc for the tape. My own design: a box of a head, eyes like little lamps, a speaker for a
chest because it hums, an aerial that flashes while it's working, and two wheels."""
import numpy as np,sys
from PIL import Image
W,H=64,72;bm=np.zeros((H,W),int);ink={}           # ink by cell; paper's always black
def box(x0,y0,x1,y1,fill=0):
    if fill:bm[y0:y1+1,x0:x1+1]=1
    else:bm[y0,x0:x1+1]=1;bm[y1,x0:x1+1]=1;bm[y0:y1+1,x0]=1;bm[y0:y1+1,x1]=1
def disc(cx,cy,r,v=1):
    y,x=np.mgrid[0:H,0:W];bm[(x-cx+.5)**2+(y-cy+.5)**2<=r*r]=v
# aerial: a ball on a stalk
disc(32,4,3.2);bm[7:10,31:33]=1
# head: cells 1-6 across, rows 1-3 down, round corners
box(9,10,54,31);bm[10,9]=bm[10,54]=bm[31,9]=bm[31,54]=0;bm[11,10]=bm[11,53]=bm[30,10]=bm[30,53]=1
bm[13:29,10]=0;bm[13:29,53]=0;bm[13:29,11]=1;bm[13:29,52]=1            # a thick edge, the sides
# ears: little bolts
box(6,17,8,23,1);box(55,17,57,23,1)
# neck and body
bm[32:35,28:36]=1;bm[33,28:36]=0
box(12,35,51,62);box(13,36,50,61)
# arms, and wheels
for x0 in(3,54):box(x0,38,x0+6,52);box(x0+2,52,x0+4,56,1)
disc(20,66,5.5);disc(20,66,3.5,0);disc(20,66,1.5);disc(44,66,5.5);disc(44,66,3.5,0);disc(44,66,1.5)
body=bm.copy()
for cy in range(9):
    for cx in range(8):ink[cx,cy]=6           # yellow, like the words it says
ink[3,0]=ink[4,0]=2                           # the light: red
# cells that change
def blank():return np.zeros((8,8),int)
def eye(dx=0,dy=0,lid=0,wide=0):
    """a lamp with a pupil in it"""
    c=blank();y,x=np.mgrid[0:8,0:8];r=3.9 if wide else 3.2;c[(x-3.5)**2+(y-3.5)**2<=r*r]=1
    px,py=3+dx,3+dy;c[py:py+2,px:px+2]=0
    if lid:c[:lid]=0
    return c
def brow(kind,side):
    c=blank()
    if kind=="flat":c[6,1:7]=1                       # careful: low, concentrating
    elif kind=="mid":c[4,1:7]=1                      # ordinary
    elif kind=="up":c[4,2:6]=1;c[5,1]=c[5,6]=1
    elif kind=="tilt":
        for i in range(6):c[3+(i//2 if side else 2-i//2),1+i]=1
    return c
def mouth(kind):
    """16 by 8: two cells"""
    m=np.zeros((8,16),int)
    if kind=="shut":m[3,3:13]=1
    elif kind=="smile":m[2,2]=m[2,13]=1;m[3,3:13]=1;m[3,2]=m[3,13]=0;m[3,3]=m[3,12]=1;m[4,4:12]=1;m[3,4:12]=0;m[2,3]=m[2,12]=1
    elif kind=="small":m[2:5,6:10]=1;m[3,7:9]=0
    elif kind=="round":
        y,x=np.mgrid[0:8,0:16];m[((x-7.5)/3.4)**2+((y-3.5)/3.4)**2<=1]=1;m[((x-7.5)/2.1)**2+((y-3.5)/2.1)**2<=1]=0
    elif kind=="wide":m[2,2:14]=1;m[5,2:14]=1;m[3:5,1]=m[3:5,14]=1;m[3:5,2:14]=0;m[3:5,4:12:2]=1
    return m
def grille(on):
    c=blank()
    for y in (1,3,5):c[y,1:7]=1 if on else 0
    if not on:c[1,1:7:2]=c[3,1:7:2]=c[5,1:7:2]=1
    return c
EYES={"ahead":eye(),"left":eye(-1,0),"right":eye(1,0),"downl":eye(-1,1),"downr":eye(1,1),"wide":eye(wide=1),"lid":eye(lid=3)}
BROWS={k:(brow(k,0),brow(k,1)) for k in("flat","mid","tilt")}
MOUTHS={k:mouth(k) for k in("shut","smile","small","round","wide")}
def dial(k):
    """16 by 8: how sure it was, nought to 8"""
    m=np.zeros((8,16),int);y,x=np.mgrid[0:8,0:16];d=np.hypot(x-7.5,y-7);m[(d<=7.2)&(d>=6.2)&(y<=6)]=1;m[7,1:15]=1
    a=np.pi*(.8-.6*k/8)                               # 144 degrees (not sure) to 36 (sure): never along the base, so a low one still reads as a needle
    for t in np.linspace(0,5.2,12):m[int(round(7-t*np.sin(a))),int(round(7.5+t*np.cos(a)))]=1
    return m
DIALS=[dial(k) for k in range(9)]
CELLS=dict(dial=(3,6),eyeL=(2,2),eyeR=(5,2),browL=(2,1),browR=(5,1),mouth=(3,3),grilleL=(3,5),grilleR=(4,5))
KEEP=dict(browL=range(0,3),browR=range(0,3),mouth=range(7,8))       # rows of the cell that are the head's own edge, kept
def put(b,cell,c):
    cx,cy=CELLS[cell];w=c.shape[1];old=body[cy*8:cy*8+8,cx*8:cx*8+w].copy();n=c.copy()
    for r in KEEP.get(cell,()):n[r]=old[r]
    b[cy*8:cy*8+8,cx*8:cx*8+w]=n
def frame(e="ahead",br="flat",mo="shut",gr=0,light=1,su=4):
    b=body.copy();put(b,"eyeL",EYES[e]);put(b,"eyeR",EYES[e]);put(b,"browL",BROWS[br][0]);put(b,"browR",BROWS[br][1]);put(b,"mouth",MOUTHS[mo])
    put(b,"dial",DIALS[su]);put(b,"grilleL",grille(gr));put(b,"grilleR",grille(gr));I=dict(ink);I[2,2]=I[5,2]=7;I[3,5]=I[4,5]=6
    if not light:I[3,0]=I[4,0]=1
    return b,I
PAL=[(0,0,0),(0,0,215),(215,0,0),(215,0,215),(0,215,0),(0,215,215),(215,215,0),(215,215,215)]
def png(b,I,k=8):
    im=np.zeros((H,W,3),np.uint8)
    for cy in range(9):
        for cx in range(8):
            c=PAL[I[cx,cy]];sl=b[cy*8:cy*8+8,cx*8:cx*8+8];im[cy*8:cy*8+8,cx*8:cx*8+8][sl==1]=c
    return Image.fromarray(im).resize((W*k,H*k),0)
def inc(f):
    """for the tape: the robot cell by cell, its colours, and every cell that changes"""
    b,I=frame("ahead","mid","shut",0,0,0);o=["; face.inc: made by face.py. The robot, 8 cells by 9, and the cells of it that change"]
    db=lambda a:"        db "+",".join(str(int("".join(map(str,r)),2)) for r in a)
    o.append("ROBOT:")
    for cy in range(9):
        for cx in range(8):o.append(db(b[cy*8:cy*8+8,cx*8:cx*8+8]))
    o.append("RATTR:  db "+",".join(str(I[cx,cy]) for cy in range(9) for cx in range(8)))
    o.append("EYES:");o+= [db(EYES[k]) for k in("ahead","left","right","downl","downr","wide","lid")]
    def kept(cell,c):                                 # the head's own edge rows go in the table too, so poking a cell never cuts the outline
        cx,cy=CELLS[cell];n=c.copy();old=body[cy*8:cy*8+8,cx*8:cx*8+c.shape[1]]
        for r in KEEP.get(cell,()):n[r]=old[r]
        return n
    o.append("BROWS:");o+=[db(kept(("browL","browR")[i],BROWS[k][i])) for k in("flat","mid","tilt") for i in (0,1)]
    def two(m):return [db(m[:,:8]),db(m[:,8:])]
    o.append("MOUTHS:")
    for k in("shut","smile","small","round","wide"):o+=two(kept("mouth",MOUTHS[k]))
    o.append("DIALS:")
    for d in DIALS:o+=two(d)
    o.append("GRILLE:");o+=[db(grille(0)),db(grille(1))]
    open(f,"w").write("\n".join(o)+"\n")
if __name__=="__main__":
    inc("face.inc")
    png(*frame("ahead","mid","shut",0,0,0)).save("robot.png")
    F=[("ahead","flat","shut",0,1,0),("downl","flat","small",1,1,2),("wide","mid","round",1,1,8),("right","tilt","wide",1,1,5),("lid","flat","smile",0,0,4),("lid","mid","smile",0,0,1)]
    sh=Image.new("RGB",(len(F)*(W*4+16),H*4+16),(40,40,40))
    for i,f in enumerate(F):sh.paste(png(*frame(*f),4),(8+i*(W*4+16),8))
    sh.save("frames.png");print("drawn")
