#!/usr/bin/env python3
"""Create a multi-scene vertical product promo from a real product photo.

Scenes are animated crops of the supplied photo. They do not invent new
product angles or details. Text overlays are English for reliable rendering;
voiceover can be Urdu or English.
"""
import argparse
import asyncio
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def run(cmd):
    print("+", " ".join(map(str, cmd)), flush=True)
    subprocess.run(cmd, check=True)

def clean_text(value):
    return str(value).replace("\\", " ").replace(":", " ").replace("'", " ").replace("%", " ").replace(",", " ").replace("[", " ").replace("]", " ").replace(";", " ").strip()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--product-id", required=True)
    parser.add_argument("--language", choices=["ur", "en"], default="ur")
    parser.add_argument("--duration", type=int, default=24)
    args = parser.parse_args()

    catalog_file = ROOT / "data" / "products.json"
    if not catalog_file.exists():
        sys.exit("Missing data/products.json.")
    catalog = json.loads(catalog_file.read_text(encoding="utf-8"))
    product = next((p for p in catalog.get("products", []) if p.get("id") == args.product_id), None)
    if not product:
        sys.exit(f"Product '{args.product_id}' was not found in data/products.json.")

    image = ROOT / product.get("image", "")
    if not image.is_file():
        sys.exit(f"Product image not found: {image}")
    if not product.get("name"):
        sys.exit("Product name is required.")

    try:
        import edge_tts
    except ImportError:
        sys.exit("edge-tts is missing. Install requirements-phase2.txt.")

    if args.language == "ur":
        voice = "ur-PK-AsadNeural"
        narration = product.get("narration_ur") or f"{product['name']}۔ آرڈر کے لیے واٹس ایپ پر رابطہ کریں۔"
    else:
        voice = "en-US-GuyNeural"
        narration = product.get("narration_en") or f"Discover {product['name']}. Message us on WhatsApp to order."

    out_dir = ROOT / "output"
    work_dir = out_dir / "phase3_work"
    out_dir.mkdir(exist_ok=True)
    work_dir.mkdir(exist_ok=True)
    audio = work_dir / f"{args.product_id}_{args.language}.mp3"
    final_video = out_dir / f"{args.product_id}_{args.language}_phase3.mp4"

    async def make_audio():
        await edge_tts.Communicate(narration, voice).save(str(audio))
    asyncio.run(make_audio())

    duration = max(20, min(args.duration, 30))
    # Five visual beats. Each is a different animated crop of the SAME real photo.
    scene_specs = [
        ("NEW ARRIVAL", 1.00, "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
        ("FABRIC DETAIL", 1.08, "iw/2-(iw/zoom/2)", "ih*0.42-(ih/zoom/2)"),
        ("PREMIUM FINISH", 1.12, "iw*0.58-(iw/zoom/2)", "ih*0.55-(ih/zoom/2)"),
        ("COLOUR: " + clean_text(product.get("colour", "")), 1.06, "iw*0.42-(iw/zoom/2)", "ih*0.50-(ih/zoom/2)"),
        ("ORDER ON WHATSAPP", 1.02, "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),
    ]
    per_scene = duration / len(scene_specs)
    segment_paths = []
    font = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    title = clean_text(product["name"])
    fabric = clean_text(product.get("fabric", ""))
    price = clean_text(product.get("price", ""))
    detail_line = " | ".join(x for x in [fabric, ("Rs. " + price) if price else ""] if x)

    for index, (headline, start_zoom, x_expr, y_expr) in enumerate(scene_specs, start=1):
        segment = work_dir / f"scene_{index}.mp4"
        segment_paths.append(segment)
        safe_headline = clean_text(headline)
        # zoompan uses a slow incremental zoom. Distinct framing expressions
        # create scene variation without pretending the source photo has new angles.
        zoom_expr = f"min({start_zoom}+on*0.0008,1.18)"
        vf = (
            "scale=1400:2488:force_original_aspect_ratio=increase,"
            "crop=1400:2488,"
            f"zoompan=z='{zoom_expr}':x='{x_expr}':y='{y_expr}':d=1:s=1080x1920:fps=30,"
            f"drawtext=fontfile={font}:text='{title}':fontcolor=white:fontsize=48:"
            "x=(w-text_w)/2:y=130:box=1:boxcolor=black@0.48:boxborderw=22,"
            f"drawtext=fontfile={font}:text='{safe_headline}':fontcolor=white:fontsize=40:"
            "x=(w-text_w)/2:y=h-360:box=1:boxcolor=black@0.50:boxborderw=20"
        )
        if index == 5 and detail_line:
            vf += (
                f",drawtext=fontfile={font}:text='{detail_line}':fontcolor=white:fontsize=34:"
                "x=(w-text_w)/2:y=h-255:box=1:boxcolor=black@0.45:boxborderw=16"
            )
        run([
            "ffmpeg", "-y", "-loop", "1", "-i", str(image), "-t", f"{per_scene:.3f}",
            "-vf", vf, "-an", "-r", "30", "-c:v", "libx264", "-preset", "ultrafast",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(segment)
        ])

    concat_file = work_dir / "concat.txt"
    concat_file.write_text("".join(f"file '{p.as_posix()}'\n" for p in segment_paths), encoding="utf-8")
    silent_video = work_dir / "silent.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
         "-c", "copy", str(silent_video)])

    # Pad narration if it is shorter than the visual edit; final video remains at target duration.
    run(["ffmpeg", "-y", "-i", str(silent_video), "-i", str(audio),
         "-filter_complex", "[1:a]apad[a]", "-map", "0:v:0", "-map", "[a]",
         "-t", str(duration), "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
         "-movflags", "+faststart", str(final_video)])

    print(f"VIDEO_READY={final_video}")
    print("SCENE_COUNT=5")
    print("NOTE=Scenes are animated crops of the supplied original photo.")

if __name__ == "__main__":
    main()
