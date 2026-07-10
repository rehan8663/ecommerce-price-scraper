"""
E-commerce Price Scraper
========================

Scrapes a full product catalog (title, price, rating, availability, category)
across paginated listing pages and exports the data to CSV and Excel.

Target: https://books.toscrape.com  (a public sandbox built for scraping practice)
The parsing layer is intentionally isolated so the same structure can be pointed
at a real store by editing the selectors in `parse_product`.

Author: Rehan
License: MIT
"""

from __future__ import annotations

import argparse
import csv
import logging
import re
import time
from dataclasses import dataclass, asdict
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"
CATALOGUE_URL = urljoin(BASE_URL, "catalogue/page-1.html")

RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("ecommerce-scraper")


@dataclass
class Product:
    title: str
    price: float
    currency: str
    rating: int
    availability: str
    product_url: str


class EcommerceScraper:
    """A polite, resumable catalogue scraper."""

    def __init__(self, delay: float = 0.5, timeout: int = 20):
        self.delay = delay
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/124.0 Safari/537.36"
                )
            }
        )

    def _get(self, url: str) -> BeautifulSoup:
        resp = self.session.get(url, timeout=self.timeout)
        resp.raise_for_status()
        resp.encoding = resp.apparent_encoding or "utf-8"
        return BeautifulSoup(resp.text, "lxml")

    @staticmethod
    def parse_product(card, page_url: str) -> Product:
        title = card.h3.a["title"].strip()
        price_text = card.select_one(".price_color").get_text(strip=True)
        match = re.search(r"([£$€])?\s*([\d]+(?:\.\d{1,2})?)", price_text)
        currency = match.group(1) or ""
        price = float(match.group(2))
        rating_word = card.select_one("p.star-rating")["class"][1]
        availability = card.select_one(".availability").get_text(strip=True)
        rel = card.h3.a["href"]
        product_url = urljoin(page_url, rel)
        return Product(
            title=title,
            price=price,
            currency=currency,
            rating=RATING_MAP.get(rating_word, 0),
            availability=availability,
            product_url=product_url,
        )

    def scrape(self, max_pages: int | None = None) -> list[Product]:
        products: list[Product] = []
        url = CATALOGUE_URL
        page = 1
        while url:
            if max_pages and page > max_pages:
                break
            log.info("Fetching page %s", page)
            soup = self._get(url)
            cards = soup.select("article.product_pod")
            for card in cards:
                products.append(self.parse_product(card, url))
            next_link = soup.select_one("li.next a")
            if next_link:
                url = urljoin(url, next_link["href"])
                page += 1
                time.sleep(self.delay)
            else:
                url = None
        log.info("Collected %s products across %s page(s)", len(products), page)
        return products


def export_csv(products: list[Product], path: str) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(asdict(products[0]).keys()))
        writer.writeheader()
        for p in products:
            writer.writerow(asdict(p))
    log.info("Wrote CSV -> %s", path)


def export_excel(products: list[Product], path: str) -> None:
    try:
        import pandas as pd
    except ImportError:
        log.warning("pandas not installed; skipping Excel export")
        return
    df = pd.DataFrame([asdict(p) for p in products])
    df.to_excel(path, index=False)
    log.info("Wrote Excel -> %s", path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Scrape an e-commerce catalogue.")
    parser.add_argument("--max-pages", type=int, default=None,
                        help="Limit number of pages (default: all).")
    parser.add_argument("--delay", type=float, default=0.5,
                        help="Seconds to wait between requests.")
    parser.add_argument("--csv", default="output/products.csv")
    parser.add_argument("--excel", default="output/products.xlsx")
    args = parser.parse_args()

    import os
    os.makedirs("output", exist_ok=True)

    scraper = EcommerceScraper(delay=args.delay)
    products = scraper.scrape(max_pages=args.max_pages)
    if not products:
        log.error("No products scraped.")
        return
    export_csv(products, args.csv)
    export_excel(products, args.excel)


if __name__ == "__main__":
    main()
