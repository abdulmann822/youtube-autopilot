#!/usr/bin/env python3
"""Render ALNOOR Phase 6 vertical winter-fabric advertisement."""
import argparse, asyncio, subprocess, sys
from pathlib import Path
import edge_tts

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets" / "phase6"
OUT = ROOT / "output"
W, H, FPS = 1080, 1920, 30
CLIP = 8.5
FADE = 0.5
SCENES = [
    ("scene-01-collection.jpg", "ALNOOR Winter Collection"),
    ("scene-02-blue-fabric.jpg", "Navy Blue Unstitched Fabric"),
    ("scene-03-blue-texture.jpg", "Fabric Texture & Detail"),
    ("scene-04-model.jpg", "Navy Blue Shalwar Kameez"),
    ("scene-05-product-display.jpg", "Complete Product Presentation"),
    ("scene-06-order-screen.jpg", "Order on WhatsApp"),
]
URDU = (
    "السلام علیکم جی! پیش ہے النور شلوار فیبرک کی ونٹر کلیکشن۔ "
    "آج ہم آپ کو نیوی بلیو رنگ کا اَن سٹچڈ فیبرک دکھا رہے ہیں۔ "
    "اس کے رنگ، بناوٹ اور کپڑے کی تفصیل دیکھیے۔ "
    "اسی رنگ کا شلوار قمیض اسٹائل بھی آپ کے سامنے ہے۔ "
    "قیمت ہے پچیس سو۔ آرڈر یا مزید معلومات کے لیے واٹس ایپ پر رابطہ کریں۔ "
    "نمبر ہے صفر تین دو آٹھ، چار تین نو، دو ایک، دو دو۔ شکریہ!"
)
ENGLISH = (
    "Welcome to ALNOOR Shalwar Fabric. Explore our winter collection. "
    "Here is the navy blue unstitched fabric, with a closer look at its texture and finish. "
    "See the complete shalwar kameez style presentation. The price is 2500. "
    "For orders and details, contact us on WhatsApp at 0328 439 2122. Thank you."
)

def run(cmd):
    subprocess.run(cmd, check=True)

async def make_voice(text, voice, path):
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(str(path))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--language", choices=["ur", "en"], default="ur")
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    missing = [f for f, _ in SCENES if not (ASSETS / f).exists()]
    if missing:
        raise SystemExit("Missing scene assets: " + ", ".join(missing))

    # Six moving still-image clips. Each scene gets a distinct pan direction.
    clips = []
    expressions = [
        "x='iw/2-(iw/zoom/2)+on*0.18':y='ih/2-(ih/zoom/2)'",
        "x='iw/2-(iw/zoom/2)-on*0.16':y='ih/2-(ih/zoom/2)'",
        "x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)+on*0.14'",
        "x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)-on*0.14'",
        "x='iw/2-(iw/zoom/2)+on*0.12':y='ih/2-(ih/zoom/2)+on*0.08'",
        "x='iw/2-(iw/zoom/2)-on*0.12':y='ih/2-(ih/zoom/2)-on*0.08'",
    ]
    for i, (filename, _) in enumerate(SCENES):
        clip = OUT / f"scene-{i+1:02d}.mp4"
        expr = expressions[i]
        vf = (
            f"scale=1200:2134:force_original_aspect_ratio=increase,"
            f"crop=1200:2134,zoompan=z='min(zoom+0.00035,1.06)':"
            f"{expr.split(':')[0]}:{expr.split(':')[1]}:d={int(CLIP*FPS)}:"
            f"s={W}x{H}:fps={FPS},setsar=1,format=yuv420p"
        )
        run(["ffmpeg", "-y", "-loop", "1", "-i", str(ASSETS / filename),
             "-t", str(CLIP), "-vf", vf, "-an", "-c:v", "libx264",
             "-preset", "veryfast", "-crf", "20", str(clip)])
        clips.append(clip)

    inputs = []
    for clip in clips:
        inputs += ["-i", str(clip)]
    filters = []
    current = "[0:v]"
    offset = CLIP - FADE
    for i in range(1, len(clips)):
        out_label = f"[v{i}]"
        filters.append(f"{current}[{i}:v]xfade=transition=fade:duration={FADE}:offset={offset:.2f}{out_label}")
        current = out_label
        offset += CLIP - FADE
    silent = OUT / "video-silent.mp4"
    run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filters),
         "-map", current, "-t", "48.5", "-an", "-c:v", "libx264",
         "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", str(silent)])

    voice = OUT / "voiceover.mp3"
    if args.language == "ur":
        text, voice_name = URDU, "ur-PK-AsadNeural"
    else:
        text, voice_name = ENGLISH, "en-US-GuyNeural"
    asyncio.run(make_voice(text, voice_name, voice))
    final = OUT / f"ALNOOR_Phase6_{args.language}.mp4"
    run(["ffmpeg", "-y", "-i", str(silent), "-i", str(voice),
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
         "-af", "apad", "-t", "48.5", "-c:a", "aac", "-b:a", "192k", str(final)])
    print(f"Rendered: {final}")

if __name__ == "__main__":
    main()
