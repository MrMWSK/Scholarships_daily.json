import json
from datetime import datetime, timezone
from pathlib import Path
import requests
from bs4 import BeautifulSoup

DATA_FILE = Path("data/scholarships.json")

# Replace with your verified, authentic scholarship source URLs
SOURCES = [
    {
        "name": "Example Official Portal",
        "url": "https://example.org/scholarships",
    }
]

def load_existing():
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    return []

def scrape_sources():
    existing = load_existing()
    known_links = {item["link"] for item in existing}
    new_items = []

    headers = {"User-Agent": "ScholarshipTrackerBot/1.0"}

    for source in SOURCES:
        try:
            resp = requests.get(source["url"], headers=headers, timeout=20)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")

            # Adjust CSS selectors to match each authentic website's HTML structure
            for card in soup.select("article.scholarship-item"):
                title_el = card.select_one("h2 a")
                deadline_el = card.select_one(".deadline")
                if not title_el:
                    continue

                link = title_el["href"].strip()
                if link in known_links:
                    continue

                new_items.append({
                    "title": title_el.get_text(strip=True),
                    "link": link,
                    "source": source["name"],
                    "deadline": deadline_el.get_text(strip=True) if deadline_el else "Check official page",
                    "found_at": datetime.now(timezone.utc).strftime("%Y-%m-%d")
                })
                known_links.add(link)

        except Exception as e:
            print(f"Error scraping {source['name']}: {e}")

    # Put newest scholarships at the top
    updated = new_items + existing
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(json.dumps(updated, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Added {len(new_items)} new scholarships. Total saved: {len(updated)}")

if __name__ == "__main__":
    scrape_sources()
