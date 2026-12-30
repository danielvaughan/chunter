"""play.py STILL OUT.jpg: the film's picture, with a play mark on it so it looks like something you can press (Pillow)"""
import sys
from PIL import Image,ImageDraw
im=Image.open(sys.argv[1]).convert("RGB").resize((1280,720),Image.LANCZOS);k=4;m=Image.new("L",(1280*k,720*k));d=ImageDraw.Draw(m);cx,cy,w,h=640*k,360*k,84*k,58*k
d.rounded_rectangle((cx-w,cy-h,cx+w,cy+h),26*k,fill=215);m=m.resize(im.size,Image.LANCZOS);im.paste((20,20,24),(0,0),m)
t=Image.new("L",(1280*k,720*k));ImageDraw.Draw(t).polygon([(cx-24*k,cy-32*k),(cx-24*k,cy+32*k),(cx+36*k,cy)],fill=255);im.paste((255,255,255),(0,0),t.resize(im.size,Image.LANCZOS));im.save(sys.argv[2],quality=88)
