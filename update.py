import html, json, re, sys, urllib.request
import xml.etree.ElementTree as ET

FEED = "https://www.merriam-webster.com/wotd/feed/rss2"

def parse(xml):
    item = ET.fromstring(xml).find("channel/item")
    word = item.findtext("title").strip()
    text = re.sub(r"(?i)<br\s*/?>|</p>", "\n", item.findtext("description"))
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    lines = [" ".join(l.split()) for l in text.split("\n") if l.strip()]
    i = next(i for i, l in enumerate(lines) if "\\" in l)
    pron = lines[i][lines[i].index("\\"):]
    date = re.search(r"for (\w+ \d+, \d{4})", " ".join(lines))
    return {"word": word, "pron": pron, "definition": lines[i + 1],
            "date": date.group(1) if date else "today",
            "link": item.findtext("link").strip()}

if __name__ == "__main__":
    req = urllib.request.Request(FEED, headers={"User-Agent": "Mozilla/5.0"})
    data = parse(urllib.request.urlopen(req, timeout=30).read())
    with open("word.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)
