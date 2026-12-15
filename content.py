import json
import os
import re
import urllib.request
import urllib.error

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")

def _fallback_package(topic, kind, language, niche, duration):
    """Offline fallback so the app remains usable before Ollama is installed."""
    if language == "English + Urdu":
        script = (
            f"[English]\nWelcome! Today we are exploring {topic}. "
            f"This video is designed for viewers interested in {niche or 'this topic'}. "
            "Stay until the end for the key takeaway.\n\n"
            f"[Urdu]\nKhush amdeed! Aaj hum {topic} ke baare mein jaanenge. "
            "Video ke aakhir tak dekhiye taake aap important points samajh sakein.\n\n"
            "[Closing]\nFollow for more useful videos. Mazeed maloomat ke liye channel subscribe karein."
        )
        description = (
            f"Learn about {topic} in English and Urdu.\n"
            f"{topic} par English aur Urdu mein maloomat.\n\n"
            "Subscribe for more original videos."
        )
    else:
        script = (
            f"Welcome! In this video, we explore {topic}. "
            f"We will cover the most useful points for {niche or 'curious viewers'}. "
            "Watch until the end for a practical takeaway. "
            "Subscribe for more original content."
        )
        description = f"Explore {topic} in this original video. Subscribe for more useful content."

    if kind == "short":
        title = f"{topic} #Shorts"
        tags = f"shorts,{topic},quick tips"
    else:
        title = f"{topic} | Complete Guide"
        tags = f"{topic},guide,explained,tutorial"

    return {
        "title": title[:100],
        "description": description,
        "tags": tags,
        "script": script,
        "provider": "offline starter template"
    }

def _extract_json(text):
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise ValueError("The local AI did not return valid JSON. Try again.")
    return json.loads(text[start:end + 1])

def generate_content(topic, kind="short", language="English + Urdu",
                     niche="", duration="45 seconds"):
    """
    Uses a local Ollama model. No paid API key is needed.
    Requires Ollama running on this Windows PC.
    """
    format_name = "YouTube Short (vertical 9:16)" if kind == "short" else "YouTube long-form video (16:9)"
    prompt = f"""
You are a professional bilingual YouTube scriptwriter.
Create original, factual, engaging content. Do not invent statistics, sources, quotations,
or breaking news. If a fact is uncertain, phrase it cautiously.
Channel niche: {niche or "Not specified; follow the topic"}
Topic: {topic}
Format: {format_name}
Target duration: {duration}
Language: {language}

Return ONLY valid JSON with exactly these keys:
"title": concise YouTube title, max 95 characters
"description": useful description with a natural call to action
"tags": comma-separated relevant tags (no misleading tags)
"script": complete spoken script with a strong opening, clear structure and closing.
For English + Urdu, write natural bilingual sections or alternating lines in English and Urdu.
For Shorts, start with a hook and keep the script suitable for the requested duration.
For long videos, include intro, clearly labeled sections, transitions and conclusion.
Avoid copyrighted song lyrics, copied scripts, deceptive claims and engagement bait.
"""
    payload = json.dumps({
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {"temperature": 0.7}
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{OLLAMA_URL}/api/generate",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=240) as response:
            result = json.loads(response.read().decode("utf-8"))
        data = _extract_json(result.get("response", ""))
        for key in ("title", "description", "tags", "script"):
            if not data.get(key):
                raise ValueError(f"AI response is missing: {key}")
        data["title"] = str(data["title"])[:100]
        data["provider"] = f"local Ollama model: {OLLAMA_MODEL}"
        return data
    except (urllib.error.URLError, TimeoutError, ConnectionError):
        # A clear offline fallback avoids blocking initial setup.
        return _fallback_package(topic, kind, language, niche, duration)

# Backwards-compatible helper used by the starter app.
def make_metadata(topic: str, kind: str) -> dict:
    return generate_content(topic, kind)
