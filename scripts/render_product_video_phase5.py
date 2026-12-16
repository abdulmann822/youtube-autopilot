#!/usr/bin/env python3
"""Phase 5: 48-second product ad with conversational Pakistani Urdu narration."""
import argparse, asyncio, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets" / "phase4"
OUT = ROOT / "output"
W, H, FPS = 1080, 1920, 30
SCENE_SECONDS = 8.5
FADE = 0.5
SCENES = [
    ("scene-01-fabric-closeup.webp", "KHADDAR COTTON", "A closer look at the fabric"),
    ("scene-02-premium-box.webp", "MEN'S UNSTITCHED SUIT", "Presented with care"),
    ("scene-03-draped-fabric.webp", "LIGHT GREY", "A calm and versatile shade"),
    ("scene-01-fabric-closeup.webp", "FABRIC DETAIL", "See the texture up close"),
    ("scene-04-folded-suit.webp", "PRICE  |  2500", "Ask us for order details"),
    ("scene-04-folded-suit.webp", "ORDER ON WHATSAPP", "0328 439 2122"),
]

def run(cmd):
    print("+", " ".join(map(str, cmd)), flush=True)
    subprocess.run(cmd, check=True)

def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for item in candidates:
        if Path(item).exists():
            return ImageFont.truetype(item, size)
    return ImageFont.load_default()

def cover_crop(im, size):
    tw, th = size
    scale = max(tw / im.width, th / im.height)
    im = im.resize((int(im.width * scale), int(im.height * scale)), Image.Resampling.LANCZOS)
    x = (im.width - tw) // 2
    y = (im.height - th) // 2
    return im.crop((x, y, x + tw, y + th))

def make_scene(photo, headline, subline, index, dest):
    source = Image.open(photo).convert("RGB")
    # Premium dark blurred background, with the complete original photo retained.
    bg = cover_crop(source, (W, H)).filter(ImageFilter.GaussianBlur(42))
    bg = ImageEnhance.Brightness(bg).enhance(0.34)
    bg = Image.blend(bg, Image.new("RGB", (W, H), (16, 19, 24)), 0.38)
    canvas = bg.convert("RGBA")
    draw = ImageDraw.Draw(canvas)

    # Editorial top label and fine gold rule.
    label_font = font(29, True)
    draw.text((70, 95), "MEN'S COLLECTION", font=label_font, fill=(235, 228, 214, 255))
    draw.line((70, 150, 330, 150), fill=(194, 166, 119, 255), width=4)

    # Different photo framing per scene; original pixels/colors are not altered.
    max_w = 940 if index in (1, 4, 5) else 960
    max_h = 1050 if index in (0, 3) else 1120
    hero = source.copy()
    hero.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
    if index == 2:  # slightly wider, lower editorial placement
        hero.thumbnail((1000, 900), Image.Resampling.LANCZOS)
    px = (W - hero.width) // 2
    py = 300 + (1050 - hero.height) // 2
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((px-14, py-14, px+hero.width+14, py+hero.height+14),
                         radius=30, fill=(0, 0, 0, 155))
    shadow = shadow.filter(ImageFilter.GaussianBlur(25))
    canvas = Image.alpha_composite(canvas, shadow)
    canvas.alpha_composite(hero.convert("RGBA"), (px, py))

    # Bottom typography panel.
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((0, 1450, W, H), fill=(10, 12, 16, 218))
    title_font = font(57, True)
    sub_font = font(31)
    words, lines, line = headline.split(), [], ""
    for word in words:
        test = (line + " " + word).strip()
        if draw.textbbox((0, 0), test, font=title_font)[2] > W - 120 and line:
            lines.append(line)
            line = word
        else:
            line = test
    if line:
        lines.append(line)
    y = 1510
    for item in lines[:2]:
        box = draw.textbbox((0, 0), item, font=title_font)
        draw.text(((W - (box[2] - box[0])) // 2, y), item,
                  font=title_font, fill=(250, 248, 243, 255))
        y += 75
    box = draw.textbbox((0, 0), subline, font=sub_font)
    draw.text(((W - (box[2] - box[0])) // 2, min(y + 12, 1680)),
              subline, font=sub_font, fill=(218, 207, 188, 255))

    if index == 5:
        cta_font = font(36, True)
        draw.rounded_rectangle((120, 1740, 960, 1850), radius=28,
                               outline=(203, 177, 130, 255), width=4)
        cta = "WHATSAPP  0328 439 2122"
        box = draw.textbbox((0, 0), cta, font=cta_font)
        draw.text(((W - (box[2] - box[0])) // 2, 1774), cta,
                  font=cta_font, fill=(255, 255, 255, 255))
    canvas.convert("RGB").save(dest, quality=96)

URDU_SCRIPT = (
    "السلام علیکم جی! کیا حال چال ہیں؟ جی، آج آپ کو دکھا رہے ہیں مردانہ شلوار قمیض کا "
    "لائٹ گرے کھدر کاٹن سوٹ۔ ذرا کپڑے کا رنگ اور اس کی بناوٹ غور سے دیکھیے۔ "
    "ہم نے آپ کو کپڑے کی تصویریں قریب سے بھی دکھائی ہیں، تاکہ آپ تفصیل دیکھ سکیں۔ "
    "یہ اَن سٹچڈ سوٹ ہے، آپ اپنی پسند کے ڈیزائن اور ناپ کے مطابق سلائی کروا سکتے ہیں۔ "
    "رنگ ہے لائٹ گرے، اور قیمت ہے پچیس سو۔ "
    "جی ہاں، پچیس سو۔ اگر آپ کو پسند آئے تو آرڈر یا مزید معلومات کے لیے "
    "واٹس ایپ پر رابطہ کر لیجیے۔ نمبر ہے صفر تین دو آٹھ، چار تین نو، دو ایک، دو دو۔ "
    "پیغام بھیجیے، ہم آپ کو تفصیل بتا دیں گے۔ بہت شکریہ جی!"
)
EN_SCRIPT = (
    "Assalam-o-alaikum. Have a look at this men's unstitched Shalwar Kameez suit "
    "in light grey Khaddar Cotton. You can see the fabric details and the neat "
    "presentation in the pictures. The price is 2500. For ordering or to ask "
    "for more details, send us a WhatsApp message on 0328 439 2122. Thank you."
)

async def make_voice(language, dest):
    import edge_tts
    if language == "ur":
        voice, text = "ur-PK-AsadNeural", URDU_SCRIPT
        # Slightly slower and lower delivery for a conversational shopkeeper feel.
        communicate = edge_tts.Communicate(text, voice, rate="-8%", pitch="-2Hz", volume="+0%")
    else:
        voice, text = "en-US-GuyNeural", EN_SCRIPT
        communicate = edge_tts.Communicate(text, voice, rate="-5%", pitch="-1Hz", volume="+0%")
    await communicate.save(str(dest))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--language", choices=["ur", "en"], default="ur")
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    work = OUT / "phase5_work"
    work.mkdir(exist_ok=True)

    for i, (filename, headline, subline) in enumerate(SCENES):
        src = ASSETS / filename
        if not src.exists():
            raise FileNotFoundError(f"Missing Phase 4 photo: {src}")
        make_scene(src, headline, subline, i, work / f"scene{i+1}.jpg")

    voice = work / "voice.mp3"
    asyncio.run(make_voice(args.language, voice))

    # Varied, restrained transitions: fade, wipe, smooth slide, circle reveal, dissolve.
    effects = [
        "z='1.08':x='(iw-iw/zoom)*on/254':y='(ih-ih/zoom)/2'",
        "z='1.0+0.00025*on':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)*0.25",
        "z='1.06':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)*(1-on/254)",
        "z='1.0+0.00022*on':x='(iw-iw/zoom)*(1-on/254)':y='(ih-ih/zoom)/2'",
        "z='1.04':x='(iw-iw/zoom)*0.35':y='(ih-ih/zoom)/2",
        "z='1.0':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2",
    ]
    clips = []
    frames = round(SCENE_SECONDS * FPS)
    for i in range(6):
        clip = work / f"clip{i+1}.mp4"
        vf = f"zoompan={effects[i]}:d=1:s={W}x{H}:fps={FPS},format=yuv420p"
        run(["ffmpeg", "-y", "-loop", "1", "-i", str(work / f"scene{i+1}.jpg"),
             "-vf", vf, "-frames:v", str(frames), "-an", "-c:v", "libx264",
             "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", str(clip)])
        clips.append(clip)

    inputs = []
    for clip in clips:
        inputs += ["-i", str(clip)]
    step = SCENE_SECONDS - FADE
    transitions = ["fade", "wipeleft", "smoothleft", "circleopen", "dissolve"]
    filters = []
    current = "[0:v]"
    for i, transition in enumerate(transitions, start=1):
        nxt = f"[v{i}]"
        offset = step * i
        filters.append(
            f"{current}[{i}:v]xfade=transition={transition}:duration={FADE}:offset={offset:.3f}{nxt}"
        )
        current = nxt
    silent = work / "silent.mp4"
    run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filters),
         "-map", current, "-an", "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "20", "-pix_fmt", "yuv420p", str(silent)])

    output = OUT / f"light-grey-suit_phase5_{args.language}.mp4"
    # Keep all spoken words. If narration is longer than the visuals, hold the final product frame.
    probe = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(voice)
    ], text=True).strip()
    voice_seconds = float(probe)
    base_video_seconds = SCENE_SECONDS * 6 - FADE * 5  # 48.5 seconds
    final_seconds = max(base_video_seconds, voice_seconds + 1.0)
    extra_video = max(0.0, final_seconds - base_video_seconds)
    # Pad whichever stream is shorter so the full narration and final CTA remain visible.
    run(["ffmpeg", "-y", "-i", str(silent), "-i", str(voice),
         "-filter_complex",
         f"[0:v]tpad=stop_mode=clone:stop_duration={extra_video:.3f}[v];"
         f"[1:a]apad=pad_dur={final_seconds:.3f},atrim=duration={final_seconds:.3f}[a]",
         "-map", "[v]", "-map", "[a]", "-t", f"{final_seconds:.3f}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         str(output)])
    print(f"SUCCESS: {output}")

if __name__ == "__main__":
    main()
