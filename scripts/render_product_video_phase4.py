#!/usr/bin/env python3
"""Phase 4: render a single 30-second professional product ad from four real photos."""
import argparse, asyncio, json, math, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets" / "phase4"
OUT = ROOT / "output"
W, H, FPS = 1080, 1920, 30
SCENES = [
    ("scene-01-fabric-closeup.webp", "DETAILS THAT SPEAK ELEGANCE", "Natural fabric texture"),
    ("scene-02-premium-box.webp", "MEN'S UNSTITCHED COLLECTION", "Premium presentation"),
    ("scene-03-draped-fabric.webp", "LIGHT GREY  |  KHADER COTTON", "A closer look"),
    ("scene-04-folded-suit.webp", "PRICE  |  2500", "Product details"),
    ("scene-04-folded-suit.webp", "ORDER NOW", "WhatsApp 0328 439 2122"),
]
DURATION = 6.36

def run(cmd):
    print("+", " ".join(map(str, cmd)))
    subprocess.run(cmd, check=True)

def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for f in candidates:
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()

def make_card(photo, headline, subline, index, dest):
    im = Image.open(photo).convert("RGB")
    # Blurred full-frame background gives the landscape photo a natural vertical canvas.
    bg = im.copy()
    scale = max(W / bg.width, H / bg.height)
    bg = bg.resize((int(bg.width*scale), int(bg.height*scale)), Image.Resampling.LANCZOS)
    x = (bg.width-W)//2; y = (bg.height-H)//2
    bg = bg.crop((x,y,x+W,y+H)).filter(ImageFilter.GaussianBlur(34))
    bg = Image.blend(bg, Image.new("RGB",(W,H),(18,20,24)), 0.52)
    # Keep the complete source photo visible as the hero image.
    fg = im.copy()
    fg.thumbnail((W-80, 1120), Image.Resampling.LANCZOS)
    # soft shadow behind the hero photo
    px = (W-fg.width)//2
    py = 330 + (1120-fg.height)//2
    shadow = Image.new("RGBA",(W,H),(0,0,0,0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((px-12,py-12,px+fg.width+12,py+fg.height+12), radius=24, fill=(0,0,0,120))
    shadow = shadow.filter(ImageFilter.GaussianBlur(22))
    canvas = Image.alpha_composite(bg.convert("RGBA"), shadow)
    canvas.alpha_composite(fg.convert("RGBA"), (px,py))
    draw = ImageDraw.Draw(canvas)
    # dark lower band improves text legibility without covering the product.
    draw.rectangle((0,1450,W,H), fill=(10,12,16,190))
    small = font(34, True); big = font(58, True); sub = font(32)
    draw.text((72,95), "MEN'S FORMAL COLLECTION", font=small, fill=(226,226,222,255))
    draw.line((72,155,330,155), fill=(190,174,143,255), width=4)
    # Fit headline to a single/two-line centered title.
    words = headline.split()
    lines=[]; line=""
    for word in words:
        test=(line+" "+word).strip()
        if draw.textbbox((0,0),test,font=big)[2] > W-144 and line:
            lines.append(line); line=word
        else: line=test
    if line: lines.append(line)
    yy=1510
    for line in lines[:2]:
        box=draw.textbbox((0,0),line,font=big)
        draw.text(((W-(box[2]-box[0]))//2,yy),line,font=big,fill=(248,247,243,255))
        yy += 76
    if subline:
        box=draw.textbbox((0,0),subline,font=sub)
        draw.text(((W-(box[2]-box[0]))//2,yy+8),subline,font=sub,fill=(218,211,198,255))
    if index == 4:
        draw.rounded_rectangle((180,1740,900,1845), radius=28, outline=(197,177,139,255), width=3)
        cta="WHATSAPP  0328 439 2122"
        cb=draw.textbbox((0,0),cta,font=font(34,True))
        draw.text(((W-(cb[2]-cb[0]))//2,1773),cta,font=font(34,True),fill=(255,255,255,255))
    canvas.convert("RGB").save(dest, quality=95)

async def make_voice(text, language, dest):
    try:
        import edge_tts
    except ImportError:
        print("edge-tts is missing. Install requirements-phase2.txt first.")
        raise
    voice = "ur-PK-AsadNeural" if language == "ur" else "en-US-GuyNeural"
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(str(dest))

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--language", choices=["ur","en"], default="ur")
    ap.add_argument("--duration", type=int, default=30)
    args=ap.parse_args()
    OUT.mkdir(exist_ok=True)
    work=OUT/"phase4_work"; work.mkdir(exist_ok=True)
    captions = [
        ("قدرتی کپڑے کی خوبصورتی، ہر تفصیل میں۔" if args.language=="ur" else "Natural fabric texture, beautifully presented."),
        ("مردانہ اَن سٹچڈ کلیکشن۔" if args.language=="ur" else "Discover our men's unstitched collection."),
        ("لائٹ گرے، خدر کاٹن۔" if args.language=="ur" else "Light Grey in Khader Cotton."),
        ("قیمت صرف 2500۔" if args.language=="ur" else "Price: 2500."),
        ("آرڈر کے لیے واٹس ایپ پر رابطہ کریں۔" if args.language=="ur" else "Message us on WhatsApp to place your order."),
    ]
    for i,(filename,headline,subline) in enumerate(SCENES):
        src=ASSETS/filename
        if not src.exists(): raise FileNotFoundError(src)
        make_card(src,headline,subline,i,work/f"card{i+1}.jpg")
    voice_text=" ".join(captions)
    voice_path=work/"voice.mp3"
    asyncio.run(make_voice(voice_text,args.language,voice_path))
    # Five different movement patterns; no repeated identical zoom effect.
    effects = [
        "z='1.10':x='(iw-iw/zoom)*on/179':y='(ih-ih/zoom)/2'",
        "z='1.0+0.00045*on':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)*0.25'",
        "z='1.08':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)*(1-on/179)'",
        "z='1.0+0.00035*on':x='(iw-iw/zoom)*(1-on/179)':y='(ih-ih/zoom)/2'",
        "z='1.0':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2'",
    ]
    clips=[]
    for i in range(5):
        clip=work/f"clip{i+1}.mp4"
        vf=f"zoompan={effects[i]}:d=1:s={W}x{H}:fps={FPS},format=yuv420p"
        run(["ffmpeg","-y","-loop","1","-i",str(work/f"card{i+1}.jpg"),"-vf",vf,
             "-frames:v",str(round(DURATION*FPS)),"-an","-c:v","libx264","-preset","veryfast",
             "-crf","20","-pix_fmt","yuv420p",str(clip)])
        clips.append(clip)
    # Crossfade the five 6-second scenes into one continuous 30-second film.
    inputs=[]
    for c in clips: inputs += ["-i",str(c)]
    fade=0.45
    step = DURATION - fade
    filter_parts=[f"[0:v][1:v]xfade=transition=fade:duration={fade}:offset={step:.6f}[v1]"]
    current="[v1]"
    # each additional scene begins 5.55 seconds after the previous start
    for i in range(2,5):
        nxt=f"[v{i}]"
        offset=step*i
        filter_parts.append(f"{current}[{i}:v]xfade=transition=fade:duration=0.45:offset={offset}{nxt}")
        current=nxt
    run(["ffmpeg","-y",*inputs,"-filter_complex",";".join(filter_parts),
         "-map",current,"-an","-c:v","libx264","-preset","veryfast","-crf","20",
         "-pix_fmt","yuv420p",str(work/"silent.mp4")])
    # Add a gentle audio fade and fit narration to the finished video.
    output=OUT/f"light-grey-suit_phase4_{args.language}.mp4"
    run(["ffmpeg","-y","-i",str(work/"silent.mp4"),"-i",str(voice_path),
         "-filter:a","apad,afade=t=out:st=27:d=3","-map","0:v:0","-map","1:a:0",
         "-t",str(args.duration),"-c:v","copy","-c:a","aac","-b:a","192k",
         str(output)])
    print(f"SUCCESS: {output}")

if __name__=="__main__":
    main()
