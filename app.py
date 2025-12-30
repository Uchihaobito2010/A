from flask import Flask, request, jsonify
import requests, html
from bs4 import BeautifulSoup
from user_agent import generate_user_agent

app = Flask(__name__)

CREDITS = "Made by @Aotpy"
CONTACT = "Contact @Aotpy"


def fetch_media(insta_url: str):
    """
    Tries to fetch media (reel/post/story public) using provider HTML parsing.
    Returns (media_list, error_message)
    """
    try:
        provider = (
            "https://snapdownloader.com/tools/instagram-downloader/download?url="
            + requests.utils.quote(insta_url.strip(), safe="")
        )

        headers = {
            "User-Agent": generate_user_agent(),
            "Referer": "https://snapdownloader.com/",
            "Accept-Language": "en-US,en;q=0.9"
        }

        r = requests.get(provider, headers=headers, timeout=25)
        if r.status_code != 200:
            return None, "Provider not reachable"

        soup = BeautifulSoup(r.text, "html.parser")
        media = []

        # 1) Any direct download links
        for a in soup.find_all("a", href=True):
            href = html.unescape(a["href"])
            if href.endswith((".mp4", ".jpg", ".jpeg", ".png")):
                media.append({
                    "type": "video" if href.endswith(".mp4") else "image",
                    "url": href
                })

        # 2) <video> tags fallback
        for v in soup.find_all("video"):
            if v.get("src"):
                media.append({"type": "video", "url": v["src"]})
            s = v.find("source")
            if s and s.get("src"):
                media.append({"type": "video", "url": s["src"]})

        # 3) og:video fallback (important)
        ogv = soup.find("meta", property="og:video")
        if ogv and ogv.get("content"):
            media.append({"type": "video", "url": ogv["content"]})

        # Deduplicate
        unique, seen = [], set()
        for m in media:
            if m["url"] not in seen:
                unique.append(m)
                seen.add(m["url"])

        if not unique:
            return None, "Provider blocked or page structure changed"

        return unique, None

    except Exception as e:
        return None, str(e)


@app.route("/")
def root():
    return jsonify({
        "status": "online",
        "endpoint": "/Tobi",
        "usage": "/Tobi?url=INSTAGRAM_URL",
        "supports": ["reel", "post", "carousel", "story (public)"],
        "credits": CREDITS
    })


@app.route("/Tobi")
def tobi():
    insta_url = request.args.get("url")

    if not insta_url:
        return jsonify({
            "success": False,
            "error": "Missing 'url' parameter",
            "contact": CONTACT
        }), 400

    media, error = fetch_media(insta_url)

    if error:
        return jsonify({
            "success": False,
            "error": error,
            "contact": CONTACT
        }), 500

    return jsonify({
        "success": True,
        "count": len(media),
        "media": media,
        "credits": CREDITS
    })


# required for Vercel
app = app
