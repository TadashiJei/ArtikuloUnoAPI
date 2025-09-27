import re
import time
from typing import Iterable, List, Optional, Dict
from urllib.parse import urljoin, urlparse
from urllib import robotparser

import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "ArtikuloUNO Scraper (contact: your-email@example.com)"}


class LawphilScraper:
    base_url = "https://lawphil.net"

    def __init__(self, delay_seconds: float = 1.0):
        self.delay_seconds = delay_seconds
        self._rp = None
        # Section-specific main content selectors (heuristics)
        self.section_selectors = [
            (re.compile(r"/judjuris/", re.I), [
                'div#content', 'article', 'main', 'div#main', 'div.content', 'div[role="main"]', 'td#content'
            ]),
            (re.compile(r"/statutes/|/repacts/|/presdecs/", re.I), [
                'div#content', 'article', 'main', 'div#main'
            ]),
        ]

    def _robots(self) -> robotparser.RobotFileParser:
        if self._rp is None:
            rp = robotparser.RobotFileParser()
            rp.set_url(urljoin(self.base_url, "/robots.txt"))
            try:
                rp.read()
            except Exception:
                pass
            self._rp = rp
        return self._rp

    def allowed(self, url: str) -> bool:
        try:
            return self._robots().can_fetch(HEADERS["User-Agent"], url)
        except Exception:
            return True

    def fetch(self, url: str) -> Optional[str]:
        if not self.allowed(url):
            return None
        time.sleep(self.delay_seconds)
        resp = requests.get(url, headers=HEADERS, timeout=30)
        if resp.status_code == 200:
            return resp.text
        return None

    def parse_links(self, html: str, selector: str = "a") -> List[str]:
        soup = BeautifulSoup(html, "lxml")
        links = []
        for a in soup.select(selector):
            href = a.get("href")
            if not href:
                continue
            if href.startswith("/"):
                links.append(urljoin(self.base_url, href))
            elif href.startswith("http"):
                links.append(href)
        return links

    def extract_text(self, html: str, url: Optional[str] = None) -> str:
        soup = BeautifulSoup(html, "lxml")
        for tag in soup(["script", "style", "nav", "footer", "header"]):
            tag.decompose()
        # Try section-specific selectors first
        candidates = []
        if url:
            for pat, sels in self.section_selectors:
                if pat.search(url):
                    candidates.extend(sels)
        # Fallback generic candidates
        candidates += [
            'main',
            'article',
            'div#content',
            'div.content',
            'div#main',
            'div[role="main"]',
            'td#content',
        ]
        node = None
        for sel in candidates:
            node = soup.select_one(sel)
            if node:
                break
        if node is None:
            node = soup.body or soup
        text = node.get_text(separator=" ")
        text = self.clean_content(" ".join(text.split()))
        return text

    @staticmethod
    def clean_content(text: str) -> str:
        # Remove boilerplate phrases commonly seen on Lawphil pages
        boilerplate = [
            "Printer-friendly",
            "Back to Top",
            "Lawphil Project",
            "Published on the World Wide Web",
            "Republic of the Philippines",
        ]
        for phrase in boilerplate:
            text = text.replace(phrase, " ")
        # Collapse spaces again
        text = " ".join(text.split())
        return text

    def extract_metadata(self, html: str) -> Dict[str, Optional[str]]:
        soup = BeautifulSoup(html, "lxml")
        title = None
        # Try <title> or prominent headings
        if soup.title and soup.title.string:
            title = soup.title.string.strip()
        if not title:
            h1 = soup.find("h1")
            if h1 and h1.get_text():
                title = h1.get_text(strip=True)
        # Heuristic regex for docket numbers and dates
        text = soup.get_text(separator=" ")
        text = " ".join(text.split())
        docket = None
        # common patterns like G.R. No. 123456 or A.M. No. 00-0-00
        m = re.search(r"(G\.R\.\s*No\.?\s*[\w\-]+|A\.M\.\s*No\.?\s*[\w\-]+)", text)
        if m:
            docket = m.group(1)
        date = None
        m2 = re.search(r"\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s+\d{4}\b", text)
        if m2:
            date = m2.group(0)
        return {"title": title, "docket": docket, "date": date}


if __name__ == "__main__":
    scraper = LawphilScraper()
    html = scraper.fetch("https://lawphil.net/judjuris/juri2024/")
    if html:
        print("Found", len(html), "chars")
        links = scraper.parse_links(html)
        print("Links:", len(links))
