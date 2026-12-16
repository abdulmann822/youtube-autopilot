    for i, (filename, headline, subline) in enumerate(SCENES):
        src = ASSETS / filename
        if not src.exists():
            raise FileNotFoundError(f"Missing Phase 4 photo: {src}")
        make_scene(src, headline, subline, i, work / f"scene{i + 1}.jpg")

    voice = work / "voice.mp3"
    asyncio.run(make_voice(args.language, voice))

    # Correctly quoted zoompan expressions for all six scenes.
    effects = [
        "z='1.08':x='(iw-iw/zoom)*on/254':y='(ih-ih/zoom)/2'",
        "z='1.0+0.00025*on':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)*0.25'",
        "z='1.06':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)*(1-on/254)'",
        "z='1.0+0.00022*on':x='(iw-iw/zoom)*(1-on/254)':y='(ih-ih/zoom)/2'",
        "z='1.04':x='(iw-iw/zoom)*0.35':y='(ih-ih/zoom)/2'",
        "z='1.0':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2'",
    ]

    clips = []
    frames = round(SCENE_SECONDS * FPS)

    for i in range(6):
        clip = work / f"clip{i + 1}.mp4"
        vf = f"zoompan={effects[i]}:d=1:s={W}x{H}:fps={FPS},format=yuv420p"
        run([
            "ffmpeg", "-y", "-loop", "1",
            "-i", str(work / f"scene{i + 1}.jpg"),
            "-vf", vf, "-frames:v", str(frames), "-an",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-pix_fmt", "yuv420p", str(clip),
        ])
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
            f"{current}[{i}:v]xfade=transition={transition}:"
            f"duration={FADE}:offset={offset:.3f}{nxt}"
        )
        current = nxt

    silent = work / "silent.mp4"
    run([
        "ffmpeg", "-y", *inputs,
        "-filter_complex", ";".join(filters),
        "-map", current, "-an",
        "-c:v", "libx264", "-preset", "veryfast",
        "-crf", "20", "-pix_fmt", "yuv420p", str(silent),
    ])

    output = OUT / f"light-grey-suit_phase5_{args.language}.mp4"

    # Keep all spoken words. If narration is longer than the visuals,
    # hold the final product frame.
    probe = subprocess.check_output(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(voice),
        ],
        text=True,
    ).strip()

    voice_seconds = float(probe)
    base_video_seconds = SCENE_SECONDS * 6 - FADE * 5
    final_seconds = max(base_video_seconds, voice_seconds + 1.0)
    extra_video = max(0.0, final_seconds - base_video_seconds)

    run([
        "ffmpeg", "-y",
        "-i", str(silent), "-i", str(voice),
        "-filter_complex",
        (
            f"[0:v]tpad=stop_mode=clone:stop_duration={extra_video:.3f}[v];"
            f"[1:a]apad=pad_dur={final_seconds:.3f},"
            f"atrim=duration={final_seconds:.3f}[a]"
        ),
        "-map", "[v]", "-map", "[a]",
        "-t", f"{final_seconds:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        str(output),
    ])

    print(f"SUCCESS: {output}")


if __name__ == "__main__":
    main()
