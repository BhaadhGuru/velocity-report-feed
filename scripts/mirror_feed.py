"""Fetch the live Velocity Report RSS feed, inject the missing
channel author/owner metadata, and write feed.xml.

Deliberately text-based, not an XML re-serialisation: episode items,
GUIDs, and enclosure URLs are preserved exactly as published. Only the
three channel-level tags Spotify requires are added or replaced.
"""

import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

SOURCE_FEED = "https://muse.ai/podcasts/feed/931510680045230/965d4cb8-0025-421b-9913-a71da7859be0"
OUTPUT = "feed.xml"

# Confirmed by the show owner on Dec 11, 2026. The email is publicly
# visible in the served feed and receives Spotify's verification code.
AUTHOR = "Brandon Carpenter"
EMAIL = "brandoncnews@muse.ai"

TAGS = [
    (r"<itunes:author>.*?</itunes:author>",
     f"<itunes:author>{AUTHOR}</itunes:author>"),
    (r"<itunes:owner>.*?</itunes:owner>",
     f"<itunes:owner><itunes:name>{AUTHOR}</itunes:name>"
     f"<itunes:email>{EMAIL}</itunes:email></itunes:owner>"),
    (r"<managingEditor>.*?</managingEditor>",
     f"<managingEditor>{EMAIL} ({AUTHOR})</managingEditor>"),
]


def main() -> None:
    req = urllib.request.Request(
        SOURCE_FEED, headers={"User-Agent": "velocity-report-feed-mirror/1.0"}
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        xml = resp.read().decode("utf-8")

    channel = re.search(r"<channel\s*>", xml)
    if not channel:
        sys.exit("Source feed has no <channel>; refusing to write a broken feed.")

    updated = xml
    if "xmlns:itunes" not in updated:
        # Declare the namespace on the <rss> element so the injected
        # itunes tags stay well-formed.
        updated, count = re.subn(
            r"(<rss\b[^>]*?)(\s*>)",
            r'\1 xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd"\2',
            updated,
            count=1,
        )
        if not count:
            sys.exit("Source feed has no <rss> element; refusing to guess.")
        print("Added missing xmlns:itunes declaration.")

    missing = []
    for pattern, replacement in TAGS:
        updated, count = re.subn(pattern, replacement, updated, count=1, flags=re.DOTALL)
        if not count:
            missing.append(replacement)
    if missing:
        insert_at = re.search(r"<channel\s*>", updated).end()
        block = "\n" + "\n".join(missing)
        updated = updated[:insert_at] + block + updated[insert_at:]

    # The mirror must still be well-formed XML, carry the new fields,
    # and contain episodes. On any failure the workflow stops and the
    # last good feed stays live.
    root = ET.fromstring(updated.encode("utf-8"))
    items = root.findall("./channel/item")
    if not items:
        sys.exit("Mirrored feed has no episodes; refusing to publish it.")
    assert EMAIL in updated
    assert "<itunes:author>" in updated and "<itunes:owner>" in updated

    with open(OUTPUT, "w", encoding="utf-8") as f:
        f.write(updated)
    print(f"Wrote {OUTPUT} ({len(updated)} bytes, {len(items)} episodes)")


if __name__ == "__main__":
    main()
