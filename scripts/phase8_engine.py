
from pathlib import Path
import argparse
import json
import random
import shutil
import subprocess
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUT = ROOT / "output"

OUT.mkdir(exist_ok=True)

CONFIG_PATH = DATA / "product_config.json"
HISTORY_PATH = DATA / "trend_history.json"

C = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

STYLES = {
    "luxury_fabric_reveal": "Luxury Fabric Reveal",
    "macro_texture": "Fabric Texture Close-up",
    "colour_collection": "Winter Colour Collection",
    "complete_suit_look": "Complete Suit Look",
    "folded_suit_reveal": "Folded Suit Reveal",
    "showroom_presentation": "Premium Showroom Presentation",
    "design_details": "Design Details",
    "winter_collection": "Men's Winter Collection",
    "unstitched_fabric_showcase": "Unstitched Fabric Showcase",
    "fashion_editorial": "Men's Fashion Editorial",
    "colour_comparison": "Colour Comparison",
    "sales_advertisement": "Direct Product Advertisement",
}

HOOKS = [
    "Winter ke liye ek classy choice!",
    "Navy Blue lovers, ye collection dekhein!",
    "Apne winter wardrobe ko upgrade karein!",
    "Simple look, premium style!",
    "Aapke next Shalwar Kameez ke liye Navy Blue!",
]


def save_json(path, data):
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )


def choose_style():
    history = (
        json.loads(HISTORY_PATH.read_text(encoding="utf-8"))
        if HISTORY_PATH.exists()
        else {"used_styles": []}
    )

    available_styles = [
        style for style in C["trend_styles"]
        if style in STYLES
    ]

    if not available_styles:
        raise ValueError("No valid styles found in product_config.json")

    no_repeat = int(C.get("no_repeat_window", 5))
    recent = history.get("used_styles", [])[-no_repeat:]

    choices = [
        style for style in available_styles
        if style not in recent
    ]

    if not choices:
        choices = available_styles

    selected = random.choice(choices)

    history.setdefault("used_styles", []).append(selected)
    history["used_styles"] = history["used_styles"][-30:]

    save_json(HISTORY_PATH, history)

    return selected


def generate_metadata(style):
    product = C["product"]
    brand = C["brand"]

    hook = random.choice(HOOKS)
    colour = product["colour"]
    fabric = product["fabric"]
    name = product["name"]

    title = (
        f"{colour} Men's Shalwar Kameez | "
        f"{fabric} | {brand}"
    )

    description = (
        f"{hook}\n\n"
        f"Discover the {colour} {name} from {brand}. "
        f"Explore the product presentation and fabric details.\n\n"
        f"Price: {C['price']}\n"
        f"For orders: WhatsApp {C['whatsapp']}\n\n"
        "#MensShalwarKameez #WinterFabric "
        "#UnstitchedSuit #PakistaniMensFashion "
        "#AlnoorShalwarFabric"
    )

    return {
        "generated_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),

        "selected_style": style,
        "style_name": STYLES[style],
        "opening_hook": hook,

        "youtube_title": title,
        "youtube_description": description,

        "youtube_tags": [
            "mens shalwar kameez",
            "mens winter collection",
            "unstitched shalwar kameez",
            "navy blue shalwar kameez",
            "winter fabric for men",
            "Pakistani mens fashion",
            "mens unstitched suits",
            "ALNOOR SHALWAR FABRIC",
            "mens clothing Pakistan",
            "khaddar fabric"
        ],

        "shorts_title": (
            f"{colour} Men's Winter Suit | "
            f"{brand} #Shorts"
        ),

        "thumbnail_text_options": [
            f"{colour.upper()} COLLECTION",
            "PREMIUM WINTER FABRIC"
        ]
    }


def check_video(video_path):
    if not video_path.exists():
        raise SystemExit(f"Video not found: {video_path}")

    if video_path.stat().st_size == 0:
        raise SystemExit("Video file is empty.")

    try:
        result = subprocess.check_output(
            [
                "ffprobe",
                "-v", "error",
                "-show_entries",
                "format=duration",
                "-show_entries",
                "stream=codec_type,width,height",
                "-of", "json",
                str(video_path)
            ],
            text=True
        )
    except FileNotFoundError:
        raise SystemExit("FFprobe is not installed or not in PATH.")

    info = json.loads(result)

    duration = float(info["format"]["duration"])
    streams = info.get("streams", [])

    video_streams = [
        stream for stream in streams
        if stream.get("codec_type") == "video"
    ]

    audio_present = any(
        stream.get("codec_type") == "audio"
        for stream in streams
    )

    if not video_streams:
        raise SystemExit("No video stream found.")

    video = video_streams[0]

    checks = {
        "duration_max_40_seconds": duration <= 40.5,
        "vertical_1080x1920": (
            video.get("width") == 1080
            and video.get("height") == 1920
        ),
        "audio_present": audio_present,
        "file_nonempty": video_path.stat().st_size > 100000
    }

    report = {
        "video": str(video_path),
        "duration_seconds": duration,
        "resolution": (
            f"{video.get('width')}x{video.get('height')}"
        ),
        "checks": checks,
        "passed": all(checks.values())
    }

    save_json(OUT / "quality_report.json", report)

    print("\nVIDEO QUALITY REPORT")
    for name, passed in checks.items():
        print(f"{name}: {'PASS' if passed else 'FAIL'}")

    if not report["passed"]:
        raise SystemExit("Video quality check failed.")

    return True


def create_platform_copies(video_path):
    platforms = [
        "YouTube_Shorts",
        "Instagram_Reels",
        "Facebook_Reels",
        "TikTok"
    ]

    for platform in platforms:
        destination = OUT / f"ALNOOR_{platform}.mp4"
        shutil.copy2(video_path, destination)
        print(f"Created: {destination.name}")


def main():
    parser = argparse.ArgumentParser(
        description="ALNOOR Phase 8 Smart Marketing Engine"
    )

    parser.add_argument(
        "--video",
        help="Optional path to an already rendered video"
    )

    args = parser.parse_args()

    selected_style = choose_style()

    metadata = generate_metadata(selected_style)

    save_json(
        OUT / "SEO_METADATA_PHASE8.json",
        metadata
    )

    (OUT / "SELECTED_TREND.txt").write_text(
        selected_style + "\n" + metadata["opening_hook"],
        encoding="utf-8"
    )

    print("\nALNOOR PHASE 8")
    print("Selected style:", selected_style)
    print("Style name:", STYLES[selected_style])
    print("SEO metadata generated successfully.")

    if args.video:
        video_path = Path(args.video).resolve()

        check_video(video_path)
        create_platform_copies(video_path)

        print("\nQuality check passed.")
        print("Platform copies created successfully.")

    print("\nPhase 8 process completed.")


if __name__ == "__main__":
    main()
