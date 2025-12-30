from flask import Flask, request, jsonify
import requests, html
from bs4 import BeautifulSoup
from user_agent import generate_user_agent

app = Flask(__name__)

CREDITS = "Made by @Aotpy"
CONTACT = "Contact @Aotpy"


def scrape_instagram(url):
    try:
        target = (
            "https://snapdownloader.com/tools/instagram-downloader/download?url="
            + requests.utils.quote(url.strip(), safe="")
        )

        headers = {
            "User-Agent": generate_user_agent(),
            "Referer": "https://snapdownloader.com/"
        }

        r = requests.get(target, headers=headers, timeout=20)
        if r.status_code != 200:
            return None, "Failed to load page"

        soup = BeautifulSoup(r.text, "html.parser")
        media = []

        for a in soup.select("a.btn-download"):
            href = html.unescape(a.get("href", ""))
            if not href:
                continue

            if href.endswith((".mp4", ".jpg", ".jpeg", ".png")):
                media.append({
                    "type": "video" if href.endswith(".mp4") else "image",
                    "url": href
                })

        if not media:
            return None, "Media not found or private"

        return media, None

    except Exception as e:
        return None, str(e)


@app.route("/")
def home():
    return jsonify({
        "status": "online",
        "endpoint": "/Tobi",
        "usage": "/Tobi?url=INSTAGRAM_URL",
        "credits": CREDITS
    })


@app.route("/Tobi")
def tobi_api():
    url = request.args.get("url")

    if not url:
        return jsonify({
            "success": False,
            "error": "Missing 'url' parameter",
            "contact": CONTACT
        }), 400

    media, error = scrape_instagram(url)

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


# Vercel needs this
app = app 
