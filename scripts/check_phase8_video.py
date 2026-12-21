#!/usr/bin/env python3
"""ALNOOR Phase 8 video quality checker."""

from pathlib import Path
import argparse
import json
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"


def probe_video(video):
    result = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries",
            "format=duration,size:stream=codec_type,width,height",
            "-of", "json",
            str(video)
        ],
        capture_output=True,
        text=True,
        check=True
    )
    return json.loads(result.stdout)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--video", required=True)
    args = parser.parse_args()

    video = ROOT / args.video
    if not video.exists():
        raise FileNotFoundError(f"Video not found: {video}")

    data = probe_video(video)
    streams = data.get("streams", [])
    video_stream = next(
        (s for s in streams if s.get("codec_type") == "video"), None
    )
    audio_stream = next(
        (s for s in streams if s.get("codec_type") == "audio"), None
    )

    duration = float(data["format"]["duration"])
    size = int(data["format"]["size"])

    checks = {
        "duration_under_40_seconds": duration <= 40.5,
        "vertical_1080x1920": (
            video_stream is not None
            and video_stream.get("width") == 1080
            and video_stream.get("height") == 1920
        ),
        "audio_present": audio_stream is not None,
        "file_size_valid": size > 100000
    }

    report = {
        "video": str(video),
        "duration_seconds": round(duration, 2),
        "file_size_bytes": size,
        "checks": checks,
        "overall_status": "PASS" if all(checks.values()) else "FAIL"
    }

    OUT.mkdir(exist_ok=True)
    report_path = OUT / "PHASE8_QUALITY_REPORT.json"
    report_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print(json.dumps(report, indent=2))

    if not all(checks.values()):
        sys.exit(1)

    for platform in ["YouTube_Shorts", "Instagram_Reels",
                     "Facebook_Reels", "TikTok"]:
        destination = OUT / f"{platform}_ALNOOR.mp4"
        shutil.copy2(video, destination)

    print("\nQUALITY CHECK PASSED")
    print("Platform video copies created.")


if __name__ == "__main__":
    main()