#!/usr/bin/env python3
"""ALNOOR Phase 7: 40-second premium vertical product video."""
from pathlib import Path
import argparse, asyncio, subprocess, sys
import edge_tts

ROOT = Path(__file__).resolve().parents[1]
PHASE6 = ROOT / "assets" / "phase6"
PHASE7 = ROOT / "assets" / "phase7"
OUT = ROOT / "output"
FPS, W, H = 30, 1080, 1920
SCENE_SECONDS = 7.5
TRANSITION_SECONDS = 1.0
TOTAL_SECONDS = 40.0

SCENES = [
    ("scene-01-collection.jpg", "collection"),
    ("scene-02-blue-fabric.jpg", "fabric"),
    ("scene-03-blue-texture.jpg", "texture"),
    ("scene-04-faceless-mannequin.jpg", "mannequin"),
    ("scene-05-product-display.jpg", "display"),
    ("scene-06-order-screen.jpg", "order"),
]
TRANSITIONS = ["smoothleft", "fade", "wipeup", "circleopen", "smoothright"]

URDU = (
    "السلام علیکم! پیش ہے النور شلوار فیبرک کی پریمیم ونٹر کلیکشن۔ "
    "دیکھیے خوبصورت نیوی بلیو رنگ کا اَن سٹچڈ فیبرک۔ "
    "قریب سے دیکھیے اس کی بناوٹ اور نفیس انداز۔ "
    "اسی رنگ میں مکمل شلوار قمیض کا اسٹائل بھی پیش ہے۔ "
    "قیمت ہے پچیس سو۔ آرڈر اور مزید معلومات کے لیے واٹس ایپ پر رابطہ کریں۔ "
    "النور شلوار فیبرک، شکریہ۔"
)
ENGLISH = (
    "Welcome to Alnoor Shalwar Fabric. Discover our premium men's winter collection. "
    "Take a closer look at this elegant navy blue unstitched fabric and its texture. "
    "See the complete shalwar kameez look in a refined showroom presentation. "
    "Price: 2500. For orders and details, contact us on WhatsApp. "
    "Alnoor Shalwar Fabric. Thank you."
)

def run(cmd):
    subprocess.run(cmd, check=True)

async def make_voice(text, voice, path):
    communicate = edge_tts.Communicate(text, voice, rate="-3%", volume="+0%")
    await communicate.save(str(path))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--language", choices=["ur", "en"], default="ur")
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    work = OUT / "phase7_work"
    work.mkdir(exist_ok=True)

    image_paths = []
    for filename, _ in SCENES:
        path = PHASE7 / filename if filename.startswith("scene-04") else PHASE6 / filename
        if not path.exists():
            raise FileNotFoundError(f"Missing scene image: {path}")
        image_paths.append(path)

    clips = []
    for i, image_path in enumerate(image_paths, start=1):
        clip = work / f"scene-{i:02d}.mp4"
        # Subtle, slow camera motion only: tiny 1.00 -> 1.035 push-in.
        zoom = "min(1.0+on*0.000155,1.035)"
        vf = (
            f"scale={W}:{H}:force_original_aspect_ratio=increase,"
            f"crop={W}:{H},"
            f"zoompan=z='{zoom}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
            f"d=225:s={W}x{H}:fps={FPS},format=yuv420p"
        )
        run(["ffmpeg", "-y", "-loop", "1", "-i", str(image_path),
             "-vf", vf, "-t", str(SCENE_SECONDS), "-r", str(FPS),
             "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
             "-pix_fmt", "yuv420p", str(clip)])
        clips.append(clip)

    inputs = []
    for clip in clips:
        inputs += ["-i", str(clip)]
    filters = []
    last = "[0:v]"
    offset = SCENE_SECONDS - TRANSITION_SECONDS
    for idx, transition in enumerate(TRANSITIONS, start=1):
        out_label = f"[v{idx}]"
        filters.append(
            f"{last}[{idx}:v]xfade=transition={transition}:"
            f"duration={TRANSITION_SECONDS}:offset={offset*idx:.3f}{out_label}"
        )
        last = out_label

    silent = work / "phase7_silent.mp4"
    filter_complex = ";".join(filters)
    run(["ffmpeg", "-y", *inputs, "-filter_complex", filter_complex,
         "-map", last, "-t", str(TOTAL_SECONDS), "-r", str(FPS),
         "-c:v", "libx264", "-preset", "medium", "-crf", "19",
         "-pix_fmt", "yuv420p", str(silent)])

    voice_file = work / "voice.mp3"
    if args.language == "ur":
        narration, voice = URDU, "ur-PK-AsadNeural"
    else:
        narration, voice = ENGLISH, "en-US-GuyNeural"
    asyncio.run(make_voice(narration, voice, voice_file))

    final = OUT / f"ALNOOR_Phase7_Premium_{args.language.upper()}.mp4"
    run(["ffmpeg", "-y", "-i", str(silent), "-i", str(voice_file),
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
         "-af", "apad,atrim=0:40", "-t", "40", "-c:a", "aac",
         "-b:a", "192k", "-movflags", "+faststart", str(final)])
    print(f"Created: {final}")

if __name__ == "__main__":
    main()
