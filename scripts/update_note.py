# noteの新着記事をトップページの「最新情報」欄に反映するスクリプト
# GitHub Actions（.github/workflows/note-feed.yml）から毎日実行する。標準ライブラリだけで動く。
# index.html の <!-- NOTE_FEED_START --> と <!-- NOTE_FEED_END --> の間を書き換える。
import html
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

RSS_URL = "https://note.com/cana_riya/rss"
MAX_ITEMS = 3          # 表示する記事の数
EXCERPT_LEN = 60       # 抜粋の文字数
JST = timezone(timedelta(hours=9))
MEDIA_NS = "{http://search.yahoo.com/mrss/}"
INDEX = Path(__file__).resolve().parent.parent / "index.html"
START, END = "<!-- NOTE_FEED_START -->", "<!-- NOTE_FEED_END -->"


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "cana-riya-site-feed"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def plain(text, limit):
    """HTMLを取り除いて、先頭を limit 文字に切る"""
    t = html.unescape(re.sub(r"<[^>]+>", " ", text or ""))
    t = re.sub(r"\s+", " ", t).replace("続きをみる", "").strip()
    return t if len(t) <= limit else t[:limit] + "…"


def parse(xml_bytes):
    root = ET.fromstring(xml_bytes)
    items = []
    for it in root.iter("item"):
        link = (it.findtext("link") or "").strip()
        if not link.startswith("https://note.com/"):
            continue  # note以外のリンクは載せない
        thumb = it.find(MEDIA_NS + "thumbnail")
        img = ""
        if thumb is not None:
            img = (thumb.text or thumb.get("url") or "").strip()
        if not img.startswith("https://"):
            img = ""
        try:
            d = parsedate_to_datetime(it.findtext("pubDate")).astimezone(JST)
            date = f"{d.year}年{d.month}月{d.day}日"
        except Exception:
            date = ""
        items.append({
            "title": plain(it.findtext("title"), 80),
            "link": link,
            "img": img,
            "date": date,
            "excerpt": plain(it.findtext("description"), EXCERPT_LEN),
        })
        if len(items) >= MAX_ITEMS:
            break
    return items


def card(a):
    e = {k: html.escape(v, quote=True) for k, v in a.items()}
    pic = (f'<img src="{e["img"]}" alt="記事「{e["title"]}」の見出し画像" loading="lazy" '
           f'style="display:block;width:100%;height:100%;object-fit:cover">') if a["img"] else ""
    return f'''<article class="biz" style="min-width:0;max-width:320px;border:1px solid #E8E3DE;display:flex;flex-direction:column">
<div style="aspect-ratio:16/9;background:#F2F2F2;overflow:hidden">{pic}</div>
<div style="padding:16px">
<div style="display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;margin-bottom:8px"><span style="padding:0 10px;border:1px solid #C45832;color:#A8441F;font-size:12px;font-weight:700;line-height:22px">公式ブログ</span><span style="font-size:13px;color:#55504B">{e["date"]}</span></div>
<p style="margin:0 0 8px;font-family:'Shippori Mincho',serif;font-weight:700;font-size:15px;line-height:1.6"><a class="biz-link" href="{e["link"]}" target="_blank" rel="noopener">{e["title"]}</a></p>
<p style="margin:0;font-size:14px;color:#4A4540">{e["excerpt"]}</p>
</div>
</article>'''


def render(items):
    return "\n".join(card(a) for a in items)


def main(xml_bytes=None):
    items = parse(xml_bytes if xml_bytes is not None else fetch(RSS_URL))
    if not items:
        print("記事が取れなかったので変更しません")
        return 0
    page = INDEX.read_text(encoding="utf-8")
    pat = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pat.search(page):
        print("目印のコメントが見つかりません", file=sys.stderr)
        return 1
    new = pat.sub(lambda m: f"{START}\n{render(items)}\n{END}", page, count=1)
    if new != page:
        INDEX.write_text(new, encoding="utf-8")
        print(f"{len(items)}件の記事で更新しました")
    else:
        print("変更なし")
    return 0


if __name__ == "__main__":
    sys.exit(main())
