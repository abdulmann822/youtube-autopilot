from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import argparse,json
R=Path(__file__).resolve().parents[1]; O=R/"output"
p=argparse.ArgumentParser(); p.add_argument("--image",required=True); a=p.parse_args()
im=Image.open(a.image).convert("RGB").resize((1280,720))
m=json.loads((O/"SEO_METADATA_PHASE8.json").read_text(encoding="utf-8"))
fontpath="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
for i,t in enumerate(m["thumbnail_text_options"],1):
 c=im.copy().convert("RGBA"); d=ImageDraw.Draw(c); d.rounded_rectangle((40,470,1240,680),radius=25,fill=(0,0,0,175))
 try:f=ImageFont.truetype(fontpath,48)
 except:f=ImageFont.load_default()
 d.text((80,510),t,font=f,fill="white"); d.text((82,590),"ALNOOR SHALWAR FABRIC",font=ImageFont.truetype(fontpath,25),fill="white")
 c.convert("RGB").save(O/f"THUMBNAIL_OPTION_{i}.jpg",quality=92)
