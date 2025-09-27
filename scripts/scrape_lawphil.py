import json
import os
from pathlib import Path

from scraper.lawphil_scraper import LawphilScraper


DATA_DIR = Path("data/raw")
DATA_DIR.mkdir(parents=True, exist_ok=True)


def main():
    scraper = LawphilScraper(delay_seconds=1.0)

    start_url = "https://lawphil.net/judjuris/juri2024/"  # TODO: parameterize
    html = scraper.fetch(start_url)
    if not html:
        print("Failed to fetch start URL")
        return

    links = scraper.parse_links(html)

    for i, url in enumerate(links[:50]):  # limit for safety
        page = scraper.fetch(url)
        if not page:
            continue
        text = scraper.extract_text(page, url=url)
        meta = scraper.extract_metadata(page)
        out_file = DATA_DIR / f"doc_{i:05d}.json"
        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "id": f"doc_{i:05d}",
                    "url": url,
                    "text": text,
                    "title": meta.get("title"),
                    "date": meta.get("date"),
                    "docket": meta.get("docket"),
                },
                f,
                ensure_ascii=False,
            )
        print("Saved", out_file)


if __name__ == "__main__":
    main()
