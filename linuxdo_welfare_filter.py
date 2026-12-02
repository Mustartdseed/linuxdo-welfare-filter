#!/usr/bin/env python3
"""LINUX DO 福利羊毛 RSS 关键词过滤器。

拉取 LINUX DO 福利羊毛分类 RSS，按关键词过滤，只输出没见过的新帖，
并把已见帖子 ID 存到 seen.json 去重。纯标准库，无第三方依赖。

用法:
    python3 linuxdo_welfare_filter.py              # 默认关键词
    python3 linuxdo_welfare_filter.py -k API 免费   # 自定义关键词
    python3 linuxdo_welfare_filter.py --all         # 不过滤，输出全部新帖

配合 cron 每 2 小时跑一次，就是一个最简版的羊毛盯梢。
"""

import argparse
import json
import os
import sys
import urllib.request
import xml.etree.ElementTree as ET

RSS_URL = "https://linux.do/c/welfare/36.rss"
DEFAULT_KEYWORDS = [
    "免费 API", "白嫖", "兑换码", "限免", "额度", "API",
    "模型", "Gemini", "Claude", "DeepSeek", "GPT", "token",
]
SEEN_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "seen.json")


def fetch_rss(url: str) -> list[dict]:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = resp.read()
    root = ET.fromstring(data)
    items = []
    for item in root.iter("item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        desc = (item.findtext("description") or "").strip()
        pub = (item.findtext("pubDate") or "").strip()
        # 帖子 ID 从链接里取: https://linux.do/t/topic/{id}
        topic_id = link.rstrip("/").rsplit("/", 1)[-1] if link else ""
        items.append({"id": topic_id, "title": title, "link": link,
                      "desc": desc, "date": pub})
    return items


def load_seen() -> set:
    if os.path.exists(SEEN_FILE):
        try:
            with open(SEEN_FILE, encoding="utf-8") as f:
                return set(json.load(f))
        except (json.JSONDecodeError, OSError):
            return set()
    return set()


def save_seen(seen: set) -> None:
    tmp = SEEN_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(sorted(seen), f, ensure_ascii=False)
    os.replace(tmp, SEEN_FILE)  # 原子写入


def main() -> int:
    parser = argparse.ArgumentParser(description="LINUX DO 福利羊毛 RSS 关键词过滤器")
    parser.add_argument("-k", "--keywords", nargs="+", default=DEFAULT_KEYWORDS,
                        help="过滤关键词（标题或摘要命中任一即输出）")
    parser.add_argument("--all", action="store_true", help="不过滤，输出全部新帖")
    args = parser.parse_args()

    try:
        items = fetch_rss(RSS_URL)
    except Exception as e:
        print(f"拉取 RSS 失败: {e}", file=sys.stderr)
        return 1

    seen = load_seen()
    new_items = [it for it in items if it["id"] and it["id"] not in seen]
    for it in new_items:
        seen.add(it["id"])
    save_seen(seen)

    if not args.all:
        kws = [k.lower() for k in args.keywords]
        new_items = [it for it in new_items
                     if any(k in (it["title"] + " " + it["desc"]).lower() for k in kws)]

    if not new_items:
        print("没有新帖。")
        return 0
    for it in new_items:
        print(f"• {it['title']}\n  {it['link']}  ({it['date']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
