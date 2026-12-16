
import argparse
import asyncio
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import edge_tts

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets" / "phase4"
OUT = ROOT / "output"

W, H, FPS = 1080, 1920, 30
SCENE_SECONDS = 8
TRANSITION = 0.6

SCENES = [
    ("scene-01-fabric-closeup.webp", "KHADDAR COTTON", "A closer look at the fabric"),
    ("scene-02-premium-box.webp", "MEN'S UNSTITCHED SUIT", "Presented with care"),
    ("scene-03-draped-fabric.webp", "LIGHT GREY", "A calm and versatile shade"),
    ("scene-01-fabric-closeup.webp", "FABRIC DETAIL", "See the texture up close"),
    ("scene-04-folded-suit.webp", "PRICE  |  2500", "Ask us for order details"),
    ("scene-04-folded-suit.webp", "ORDER ON WHATSAPP", "0328 439 2122"),
]

URDU_SCRIPT = (
    "السلام علیکم جی! کیا حال چال ہیں؟ "
    "آج آپ کو دکھا رہے ہیں مردانہ شلوار قمیض کا لائٹ گرے کھدر کاٹن سوٹ۔ "
    "ذرا کپڑے کا رنگ اور اس کی بناوٹ غور سے دیکھیے۔ "
    "ہم نے آپ کو کپڑے کی تصویریں قریب سے بھی دکھائی ہیں۔ "
    "یہ اَن سٹچڈ سوٹ ہے، آپ اپنی پسند اور ناپ کے مطابق سلائی کروا سکتے ہیں۔ "
    "رنگ ہے لائٹ گرے اور قیمت ہے پچیس سو روپے۔ "
    "مزید معلومات اور آرڈر کے لیے واٹس ایپ پر رابطہ کر لیجیے۔ "
    "نمبر ہے صفر تین دو آٹھ، چار تین نو، دو ایک، دو دو۔ "
    "بہت شکریہ جی!"
)

ENGLISH_SCRIPT = (
    "Assalamualaikum! Today we are presenting a men's "
    "Light Grey Khader Cotton Shalwar Kameez suit. "
    "Take a closer look at the fabric and its texture. "
    "This is an unstitched suit, ready for tailoring "
    "according to your preferred design and measurements. "
    "The listed price is 2500. For more information "
    "and ordering details, contact us on WhatsApp at "
    "zero three two eight, four three nine, two one, two two. "
    "Thank you!"
)


def run(command):
    print("+", " ".join(map(str, command)), flush=True)
    subprocess.run(command, check=True)


def get_font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"
        if bold else
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]

    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)

    return ImageFont.load_default()


def prepare_image(path):
    image = Image.open(path).convert("RGB")

    scale = max(W / image.width, H / image.height)
    image = image.resize(
        (int(image.width * scale), int(image.height * scale)),
        Image.Resampling.LANCZOS
    )

    x = (image.width - W) // 2
    y = (image.height - H) // 2

    image = image.crop((x, y, x + W, y + H))
    image = ImageEnhance.Contrast(image).enhance(1.05)

    return image


def make_scene(photo, headline, subline, index, destination):
    image = prepare_image(photo)

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Dark transparent lower gradient
    for y in range(1050, H):
        alpha = int(175 * ((y - 1050) / (H - 1050)))
        draw.line((0, y, W, y), fill=(0, 0, 0, alpha))

    # Scene number
    small = get_font(32, True)
    draw.text(
        (75, 1450),
        f"COLLECTION  /  0{index + 1}",
        font=small,
        fill=(230, 230, 230, 255)
    )

    # Headline
    heading = get_font(64, True)
    draw.text(
        (75, 1530),
        headline,
        font=heading,
        fill=(255, 255, 255, 255),
        stroke_width=1,
        stroke_fill=(0, 0, 0, 120)
    )

    # Subline
    subtitle = get_font(34)
    draw.text(
        (78, 1635),
        subline,
        font=subtitle,
        fill=(235, 235, 235, 255)
    )

    # Small decorative line
    draw.rounded_rectangle(
        (78, 1710, 260, 1718),
        radius=4,
        fill=(220, 190, 135, 255)
    )

    image = Image.alpha_composite(
        image.convert("RGBA"), overlay
    ).convert("RGB")

    image.save(destination, quality=95)


async def create_voice(text, voice, destination):
    communicate = edge_tts.Communicate(
        text=text,
        voice=voice,
        rate="-5%",
        volume="+0%"
    )
    await communicate.save(str(destination))


def render_video(scene_files, audio_file, output_file):
    inputs = []

    for scene in scene_files:
        inputs.extend(["-loop", "1", "-t", str(SCENE_SECONDS), "-i", str(scene)])

    inputs.extend(["-i", str(audio_file)])

    filters = []

    for i in range(len(scene_files)):
        filters.append(
            f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase,"
            f"crop={W}:{H},setsar=1,"
            f"zoompan=z='min(zoom+0.0007,1.08)':"
            f"d={SCENE_SECONDS * FPS}:s={W}x{H}:fps={FPS},"
            f"format=yuv420p[v{i}]"
        )

    previous = "[v0]"
    for i in range(1, len(scene_files)):
        offset = i * (SCENE_SECONDS - TRANSITION)
        filters.append(
            f"{previous}[v{i}]xfade=transition=fade:"
            f"duration={TRANSITION}:offset={offset}[x{i}]"
        )
        previous = f"[x{i}]"

    filters.append(
        f"[{len(scene_files)}:a]apad[a]"
    )

    command = [
        "ffmpeg", "-y",
        *inputs,
        "-filter_complex", ";".join(filters),
        "-map", previous,
        "-map", "[a]",
        "-t", "55",
        "-r", str(FPS),
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "20",
        "-c:a", "aac",
        "-b:a", "192k",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(output_file)
    ]

    run(command)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--language",
        choices=["ur", "en"],
        default="ur"
    )
    args = parser.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)

    for filename, _, _ in SCENES:
        photo = ASSETS / filename
        if not photo.exists():
            raise FileNotFoundError(
                f"Missing product image: {photo}"
            )

    scene_files = []

    for i, (filename, headline, subline) in enumerate(SCENES):
        destination = OUT / f"scene_{i + 1:02d}.jpg"

        make_scene(
            ASSETS / filename,
            headline,
            subline,
            i,
            destination
        )

        scene_files.append(destination)

    if args.language == "ur":
        narration = URDU_SCRIPT
        voice = "ur-PK-UzmaNeural"
    else:
        narration = ENGLISH_SCRIPT
        voice = "en-US-GuyNeural"

    audio_file = OUT / f"voice_{args.language}.mp3"
    asyncio.run(create_voice(narration, voice, audio_file))

    final_video = OUT / f"phase5_product_{args.language}.mp4"

    render_video(
        scene_files,
        audio_file,
        final_video
    )

    print(f"VIDEO CREATED: {final_video}")


if __name__ == "__main__":
    main()
