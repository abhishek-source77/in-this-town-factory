import os, json, random, re, hashlib, urllib.parse
from pathlib import Path
from datetime import datetime, timezone
import requests
import xml.etree.ElementTree as ET
import asyncio, subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)
VOICE = "en-US-GuyNeural"

RULES = [
    "everyone is born with only one sentence they can ever say",
    "everyone receives a new name every midnight",
    "nobody can lie after sunset",
    "everyone has a countdown above their head, but nobody knows what it counts down to",
    "every door opens into a different room each morning",
    "everyone must follow the town bell, even when it rings with no sound",
    "every person can remember tomorrow but forgets yesterday",
    "everyone gets one mysterious object on their thirteenth birthday",
    "nobody is allowed to say the word 'tomorrow'",
    "every shadow moves one second before its owner"
]
CHARACTERS = ["Milo", "Nora", "Eli", "Ava", "Jay", "Rin", "Theo", "Maya", "Leo", "Zara"]
PROBLEMS = [
    "At first, {name} thought it was a harmless rule. Then one tiny detail didn't match what everyone else remembered.",
    "Most people had learned to live with it. But {name} noticed something that the town leaders had ignored.",
    "Everyone laughed when {name} tried to warn them. That changed when the same strange thing happened to the whole street.",
    "The rule seemed simple until {name} discovered that one person in town was not following it."
]
ESCALATIONS = [
    "By the next morning, the town's clocks were out of sync, streetlights flashed in a pattern, and every neighbour received the same warning.",
    "Then the rule changed without warning. Every window showed the same unfamiliar street, even though everyone was standing in their own homes.",
    "A message appeared on the town noticeboard, but it was written in handwriting that belonged to nobody alive.",
    "The town went silent. Even the loudspeaker repeated a message that had not been recorded."
]
TWISTS = [
    "The rule was never designed to control the people. It was keeping something outside the town from noticing them.",
    "The warning was not predicting the future. It was describing something that had already happened, and the town had forgotten it.",
    "The person everyone feared was actually the only one trying to protect them.",
    "The town had been repeating the same day for years. {name} was the first person to remember."
]

def fetch_trends():
    topics = []
    # Google Trends public daily trends RSS (global/India may vary by availability)
    for url in ("https://trends.google.com/trending/rss?geo=IN", "https://trends.google.com/trending/rss?geo=US"):
        try:
            r = requests.get(url, timeout=12, headers={"User-Agent":"Mozilla/5.0"})
            r.raise_for_status()
            root = ET.fromstring(r.text)
            for item in root.findall(".//item"):
                title = (item.findtext("title") or "").strip()
                if title and title not in topics:
                    topics.append(title)
            if topics:
                break
        except Exception as e:
            print("Google Trends RSS unavailable:", type(e).__name__)
    # Official YouTube mostPopular Gaming chart for India
    key = os.getenv("YOUTUBE_API_KEY")
    if key:
        try:
            params = {"part":"snippet,statistics","chart":"mostPopular","regionCode":"IN",
                      "videoCategoryId":"20","maxResults":30,"key":key}
            r = requests.get("https://www.googleapis.com/youtube/v3/videos", params=params, timeout=15)
            r.raise_for_status()
            for item in r.json().get("items", []):
                title = (item.get("snippet", {}).get("title") or "").strip()
                if title and title not in topics:
                    topics.append(title)
        except Exception as e:
            print("YouTube trend request unavailable:", type(e).__name__)
    return topics[:50]

def safe_topic(topics):
    # Trend titles are only high-level signals. Never reuse a full title as a story/script.
    candidates = []
    for t in topics:
        words = re.findall(r"[A-Za-z]{4,}", t.lower())
        for w in words:
            if w not in {"shorts","video","official","trailer","episode","gameplay","gaming","youtube","instagram"}:
                candidates.append(w)
    return random.choice(candidates) if candidates else random.choice(["mystery","clock","school","secret","storm","mirror"])

def create_story():
    topics = fetch_trends()
    date_seed = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    seed = int(hashlib.sha256(date_seed.encode()).hexdigest()[:8], 16)
    random.seed(seed)
    topic = safe_topic(topics)
    rule = random.choice(RULES)
    name = random.choice(CHARACTERS)
    problem = random.choice(PROBLEMS).format(name=name)
    escalation = random.choice(ESCALATIONS)
    twist = random.choice(TWISTS).format(name=name)
    lines = [
        f"In this town, {rule}.",
        f"But {name} noticed something nobody else did.",
        problem,
        escalation,
        f"Then {name} found a clue connected to the strange {topic} trend that had appeared all over the town.",
        f"That clue revealed the truth: {twist}",
        "And from that day on, the town never looked the same."
    ]
    title = f"In This Town, {rule.capitalize()}..."
    description = f"A fictional In This Town story. Original script and generated 3D visuals.\n\n#InThisTown #RobloxStory #Shorts #Storytime"
    data = {"title":title[:95], "description":description, "hero":name, "rule":rule,
            "trend_signal":topic, "trend_sources":topics[:15], "lines":lines,
            "narration":" ".join(lines)}
    (OUT/"story.json").write_text(json.dumps(data,indent=2),encoding="utf-8")
    (OUT/"trend_report.json").write_text(json.dumps({"collected_at":datetime.now(timezone.utc).isoformat(),
        "topics":topics[:50], "selected_signal":topic},indent=2),encoding="utf-8")
    return data

async def main():
    story = create_story()
    subprocess.run(["edge-tts","--voice",VOICE,"--rate","+8%","--text",story["narration"],
                    "--write-media",str(OUT/"voice.mp3"),"--write-subtitles",str(OUT/"captions.srt")],check=True)
    print("Story created:",story["title"],"| trend signal:",story["trend_signal"])

if __name__ == "__main__":
    asyncio.run(main())
