from flask import Flask, render_template, request, redirect, url_for, flash
from db import init_db, add_job, get_jobs, get_job, update_job
from content import generate_content
from pathlib import Path
from youtube_uploader import upload_video

BASE_DIR = Path(__file__).resolve().parent
app = Flask(__name__)
app.secret_key = "change-this-local-secret"
init_db()

@app.route("/")
def dashboard():
    return render_template("dashboard.html", jobs=get_jobs())

@app.route("/new", methods=["GET", "POST"])
def new_job():
    if request.method == "POST":
        topic = request.form.get("topic", "").strip()
        kind = request.form.get("kind", "short")
        language = request.form.get("language", "English + Urdu")
        niche = request.form.get("niche", "").strip()
        duration = request.form.get("duration", "45 seconds")
        if not topic:
            flash("Please enter a topic.")
            return redirect(url_for("new_job"))
        try:
            package = generate_content(topic, kind, language, niche, duration)
            add_job(topic, kind, package["title"], package["description"],
                    package["tags"], package["script"], language)
            flash(f"Script generated using {package.get('provider', 'AI')}.")
        except Exception as exc:
            flash(f"Generation failed: {exc}")
        return redirect(url_for("dashboard"))
    return render_template("new.html")

@app.route("/upload/<int:job_id>", methods=["POST"])
def upload(job_id):
    job = get_job(job_id)
    if not job:
        flash("Job not found.")
        return redirect(url_for("dashboard"))
    video_path = BASE_DIR / "videos" / f"job_{job_id}.mp4"
    if not video_path.exists():
        flash(f"Video file missing. Put the finished MP4 here: videos/job_{job_id}.mp4")
        return redirect(url_for("dashboard"))
    try:
        video_id = upload_video(
            str(video_path), job["title"], job["description"], job["tags"],
            privacy_status="private"
        )
        update_job(job_id, "uploaded_private", video_id)
        flash(f"Uploaded privately. YouTube video ID: {video_id}")
    except Exception as exc:
        flash(f"Upload failed: {exc}")
    return redirect(url_for("dashboard"))

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
