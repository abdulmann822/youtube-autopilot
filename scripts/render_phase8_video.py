
#!/usr/bin/env python3
"""ALNOOR Phase 8 integrated 40-second video renderer."""

from pathlib import Path
import argparse
import asyncio
import subprocess
import json

import edge_tts

ROOT = Path(__file__).resolve().parents[1]
PHASE6 = ROOT / "assets" / "phase6"
PHASE7 = ROOT / "assets" / "phase7"
OUT = ROOT / "output"
WORK = OUT / "phase8_work"

W, H, FPS = 1080, 1920, 30
SCENE_SECONDS = 7.5
TRANSITION_SECONDS = 1.0
TOTAL_SECONDS = 40.0

SCENES = {
    "collection": PHASE6 / "scene-01-collection.jpg",
    "fabric": PHASE6 / "scene-02-blue-fabric.jpg",
    "texture": PHASE6 / "scene-03-blue-texture.jpg",
    "mannequin": PHASE7 / "scene-04-faceless-mannequin.jpg",
    "display": PHASE6 / "scene-05-product-display.jpg",
    "order": PHASE6 / "scene-06-order-screen.jpg",
}

# Each style changes the visual scene order.
# The order screen remains last for the customer CTA.
STYLE_ORDERS = {
    "luxury_fabric_reveal": ["fabric", "texture", "collection", "mannequin", "display", "order"],
    "macro_texture": ["texture", "fabric", "mannequin", "display", "collection", "order"],
    "colour_collection": ["collection", "display", "fabric", "texture", "mannequin", "order"],
    "complete_suit_look": ["mannequin", "collection", "fabric", "texture", "display", "order"],
    "folded_suit_reveal": ["display", "fabric", "texture", "collection", "mannequin", "order"],
    "showroom_presentation": ["collection", "mannequin", "display", "texture", "fabric", "order"],
    "design_details": ["texture", "display", "fabric", "mannequin", "collection", "order"],
    "winter_collection": ["collection", "fabric", "mannequin", "texture", "display", "order"],
    "unstitched_fabric_showcase": ["fabric", "collection", "texture", "display", "mannequin", "order"],
    "fashion_editorial": ["mannequin", "texture", "collection", "fabric", "display", "order"],
    "colour_comparison": ["collection", "texture", "display", "fabric", "mannequin", "order"],
    "sales_advertisement": ["display", "collection", "mannequin", "fabric", "texture", "order"],
}

STYLE_TRANSITIONS = {
    "luxury_fabric_reveal": ["fade", "smoothleft", "dissolve", "wipeup", "smoothright"],
    "macro_texture": ["zoomin", "fade", "hblur", "smoothleft", "dissolve"],
    "colour_collection": ["smoothleft", "wipeup", "fade", "smoothright", "dissolve"],
    "complete_suit_look": ["fade", "circleopen", "smoothleft", "wipeup", "smoothright"],
    "folded_suit_reveal": ["wipeup", "fade", "smoothright", "dissolve", "smoothleft"],
    "showroom_presentation": ["smoothright", "fade", "wipeup", "circleopen", "dissolve"],
    "design_details": ["hblur", "zoomin", "fade", "smoothleft", "wipeup"],
    "winter_collection": ["smoothleft", "fade", "wipeup", "circleopen", "smoothright"],
    "unstitched_fabric_showcase": ["dissolve", "smoothleft", "fade", "wipeup", "smoothright"],
    "fashion_editorial": ["circleopen", "fade", "smoothleft", "dissolve", "wipeup"],
    "colour_comparison": ["wipeup", "smoothright", "fade", "smoothleft", "dissolve"],
    "sales_advertisement": ["fade", "smoothleft", "wipeup", "smoothright", "circleopen"],
}

URDU = (
    "السلام علیکم! پیش ہے النور شلوار فیبرک کی خوبصورت ونٹر کلیکشن۔ "
    "دیکھیے نفیس نیوی بلیو اَن سٹیچڈ شلوار قمیض فیبرک۔ "
    "قریب سے دیکھیے اس کے رنگ، بناوٹ اور خوبصورت انداز کو۔ "
    "مکمل شلوار قمیض کا لک بھی پیش کیا گیا ہے۔ "
    "قیمت پچیس سو ہے۔ آرڈر اور مزید معلومات کے لیے واٹس ایپ پر رابطہ کریں۔ "
    "النور شلوار فیبرک، آپ کے اعتماد کا انتخاب۔"
)

ENGLISH = (
    "Welcome to Alnoor Shalwar Fabric. "
    "Discover our men's navy blue winter unstitched collection. "
    "Take a closer look at the fabric, colour and texture. "
    "Explore the complete shalwar kameez presentation. "
    "Price: 2500. For orders and details, contact us on WhatsApp. "
    "Alnoor Shalwar Fabric. Your trusted choice."
)


def run(command):
    subprocess.run(command, check=True)


async def make_voice(text, voice, destination):
    speaker = edge_tts.Communicate(
        text, voice, rate="-3%", volume="+0%"
    )
    await speaker.save(str(destination))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--language", choices=["ur", "en"], default="ur")
    args = parser.parse_args()

    OUT.mkdir(exist_ok=True)
    WORK.mkdir(exist_ok=True)

    trend_file = OUT / "SELECTED_TREND.txt"
    if not trend_file.exists():
        raise FileNotFoundError(
            "Run phase8_engine.py first to select a creative style."
        )

    style = trend_file.read_text(encoding="utf-8").splitlines()[0].strip()

    if style not in STYLE_ORDERS:
        raise ValueError(f"Unknown creative style: {style}")

    order = STYLE_ORDERS[style]
    transitions = STYLE_TRANSITIONS[style]

    image_paths = [SCENES[name] for name in order]

    for path in image_paths:
        if not path.exists():
            raise FileNotFoundError(f"Missing scene image: {path}")

    clips = []

    for index, image_path in enumerate(image_paths, start=1):
        clip = WORK / f"scene-{index:02d}.mp4"

        # Gentle camera motion with a different starting crop per scene.
        zoom = "min(1.0+on*0.000155,1.035)"
        vf = (
            f"scale={W}:{H}:force_original_aspect_ratio=increase,"
            f"crop={W}:{H},"
            f"zoompan=z='{zoom}':"
            f"x='iw/2-(iw/zoom/2)':"
            f"y='ih/2-(ih/zoom/2)':"
            f"d=225:s={W}x{H}:fps={FPS},"
            "format=yuv420p"
        )

        run([
            "ffmpeg", "-y",
            "-loop", "1", "-i", str(image_path),
            "-vf", vf,
            "-t", str(SCENE_SECONDS),
            "-r", str(FPS),
            "-an",
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "19",
            "-pix_fmt", "yuv420p",
            str(clip)
        ])

        clips.append(clip)

    inputs = []
    for clip in clips:
        inputs.extend(["-i", str(clip)])

    filters = []
    previous = "[0:v]"

    for index, transition in enumerate(transitions, start=1):
        output_label = f"[v{index}]"
        offset = index * (SCENE_SECONDS - TRANSITION_SECONDS)

        filters.append(
            f"{previous}[{index}:v]"
            f"xfade=transition={transition}:"
            f"duration={TRANSITION_SECONDS}:"
            f"offset={offset:.3f}{output_label}"
        )
        previous = output_label

    silent_video = WORK / "phase8_silent.mp4"

    run([
        "ffmpeg", "-y",
        *inputs,
        "-filter_complex", ";".join(filters),
        "-map", previous,
        "-t", str(TOTAL_SECONDS),
        "-r", str(FPS),
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "19",
        "-pix_fmt", "yuv420p",
        str(silent_video)
    ])

    voice_file = WORK / "voice.mp3"

    if args.language == "ur":
        narration = URDU
        voice = "ur-PK-AsadNeural"
    else:
        narration = ENGLISH
        voice = "en-US-GuyNeural"

    asyncio.run(make_voice(narration, voice, voice_file))

    final_video = OUT / f"ALNOOR_Phase8_Premium_{args.language.upper()}.mp4"

    run([
        "ffmpeg", "-y",
        "-i", str(silent_video),
        "-i", str(voice_file),
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "copy",
        "-af", "apad,atrim=0:40",
        "-t", "40",
        "-c:a", "aac",
        "-b:a", "192k",
        "-movflags", "+faststart",
        str(final_video)
    ])

    report = {
        "style": style,
        "scene_order": order,
        "transitions": transitions,
        "language": args.language,
        "duration_target_seconds": TOTAL_SECONDS,
        "background_music": False,
        "video": str(final_video)
    }

    (OUT / "PHASE8_RENDER_REPORT.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("Phase 8 video created:", final_video)
    print("Selected style:", style)


if __name__ == "__main__":
    main()
