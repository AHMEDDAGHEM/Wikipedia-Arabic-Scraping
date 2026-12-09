"""Collects Wikipedia article titles, links, and metadata into CSV/JSON for preprocessing."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

FIELDS = [
    "رقم السجل",
    "عنوان المقال",
    "رابط المقال",
    "أول حرف",
    "طول العنوان",
    "طول الرابط",
]


def scrape_wikipedia(lang: str = "ar", limit: int = 500, max_pages: int = 100) -> list[dict]:
    base_url = f"https://{lang}.wikipedia.org"
    url = f"{base_url}/wiki/Special:AllPages"
    session = requests.Session()
    session.headers.update({"User-Agent": "WikipediaScrapingTutorial/1.0"})

    records: list[dict] = []
    for page in range(max_pages):
        response = session.get(url, timeout=30)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        links = soup.select("div.mw-allpages-body a")
        if not links:
            break

        for link in links:
            title = link.get_text(" ", strip=True)
            article_url = urljoin(base_url, link.get("href", ""))
            records.append(
                {
                    "رقم السجل": len(records) + 1,
                    "عنوان المقال": title,
                    "رابط المقال": article_url,
                    "أول حرف": title[0] if title else "",
                    "طول العنوان": len(title),
                    "طول الرابط": len(article_url),
                }
            )
            if len(records) >= limit:
                break

        print(f"Page {page + 1} | Records: {len(records)}")
        if len(records) >= limit:
            break

        next_url = None
        for a in soup.find_all("a", href=True):
            txt = a.get_text(" ", strip=True)
            if "Next page" in txt or "الصفحة التالية" in txt:
                next_url = urljoin(base_url, a["href"])
                break
        if not next_url:
            break
        url = next_url

    return records


def main() -> None:
    ap = argparse.ArgumentParser(description="Scrape Wikipedia article titles & links")
    ap.add_argument("--lang", default="ar", help="Wikipedia language subdomain (e.g. ar, en)")
    ap.add_argument("--limit", type=int, default=500, help="Maximum records to collect")
    ap.add_argument("--out-dir", type=Path, default=Path(__file__).resolve().parent)
    args = ap.parse_args()

    records = scrape_wikipedia(lang=args.lang, limit=args.limit)
    csv_path = args.out_dir / "wikipedia_100000_with_columns.csv"
    json_path = args.out_dir / "wikipedia_100000.json"

    with csv_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(records)

    json_path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {len(records)} records -> {csv_path.name}, {json_path.name}")


if __name__ == "__main__":
    main()
