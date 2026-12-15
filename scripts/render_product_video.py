#!/usr/bin/env python3
"""Render a vertical product-promotion video from one real product photo."""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def run(cmd):
    print("+", " ".join(map(str, cmd)))
    subprocess.run(cmd, check=True)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--product-id", required=True)
    p.add_argument("--language", choices=["ur", "en"], default="ur")
    p.add_argument("--duration", type=int, default=20)
    args = p.parse_args()

    catalog_path = ROOT / "data" / "products.json"
    if not catalog_path.exists():
        sys.exit("Missing data/products.json. Copy data/products.example.json and edit it first.")
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    product = next((x for x in catalog.get("products", []) if x.get("id") == args.product_id), None)
    if not product:
        sys.exit(f"Product id '{args.product_id}' was not found in data/products.json.")

    image = ROOT / product.get("image", "")
    if not image.is_file():
        sys.exit(f"Product image not found: {image}. Add a real product photo at that path.")
    if not product.get("name"):
        sys.exit("Product name is required.")
    whatsapp = product.get("whatsapp_number", "").strip()
    if not whatsapp or "YOUR_" in whatsapp:
        sys.exit("Set your WhatsApp number in data/products.json before rendering.")

    try:
        import edge_tts
    except ImportError:
        sys.exit("edge-tts is missing. Install requirements-phase2.txt.")

    if args.language == "ur":
        voice = "ur-PK-AsadNeural"
        narration = product.get("narration_ur") or f"{product['name']}۔ خوبصورت رنگ اور نفیس کپڑا۔ آرڈر کے لیے واٹس ایپ پر رابطہ کریں۔"
        label = "آرڈر کے لیے واٹس ایپ کریں"
        lang_tag = "ur"
    else:
        voice = "en-US-GuyNeural"
        narration = product.get("narration_en") or f"Discover {product['name']}. Check the fabric, colour and finish. Message us on WhatsApp to order."
        label = "ORDER ON WHATSAPP"
        lang_tag = "en"

    out_dir = ROOT / "output"
    out_dir.mkdir(exist_ok=True)
    audio = out_dir / f"{args.product_id}_{lang_tag}.mp3"
    video = out_dir / f"{args.product_id}_{lang_tag}.mp4"

    import asyncio
    async def make_audio():
        communicate = edge_tts.Communicate(narration, voice)
        await communicate.save(str(audio))
    asyncio.run(make_audio())

    title = product["name"].replace(":", " ").replace("'", "")
    colour = product.get("colour", "").replace(":", " ").replace("'", "")
    price = product.get("price", "").strip()
    details = " | ".join(x for x in [colour, product.get("fabric", "").strip(), price] if x)
    # Drawtext strings are passed as filter arguments; avoid shell interpolation.
    safe_title = title.replace("\\", " ").replace("%", " ").replace(",", " ")
    safe_details = details.replace("\\", " ").replace("%", " ").replace(",", " ")
    safe_cta = label.replace("\\", " ").replace("%", " ").replace(",", " ")
    font = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    vf = (
        "scale=1080:1920:force_original_aspect_ratio=increase,"
        "crop=1080:1920,"
        f"drawtext=fontfile={font}:text='{safe_title}':fontcolor=white:fontsize=58:"
        "x=(w-text_w)/2:y=120:box=1:boxcolor=black@0.48:boxborderw=24,"
        f"drawtext=fontfile={font}:text='{safe_details}':fontcolor=white:fontsize=38:"
        "x=(w-text_w)/2:y=260:box=1:boxcolor=black@0.42:boxborderw=18,"
        f"drawtext=fontfile={font}:text='{safe_cta}':fontcolor=white:fontsize=42:"
        "x=(w-text_w)/2:y=h-260:box=1:boxcolor=0x087E55@0.92:boxborderw=26"
    )
    run([
        "ffmpeg", "-y", "-loop", "1", "-i", str(image), "-i", str(audio),
        "-vf", vf, "-t", str(args.duration), "-r", "30",
        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart",
        str(video)
    ])
    print(f"VIDEO_READY={video}")
    print(f"WHATSAPP_NUMBER_CONFIGURED={whatsapp}")

if __name__ == "__main__":
    main()
