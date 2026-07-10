# E-commerce Price Scraper

A clean, resumable web scraper that walks a paginated product catalogue and extracts
structured product data — title, price, currency, star rating, availability, and the
product URL — then exports everything to **CSV** and **Excel**.

Built with `requests` + `BeautifulSoup`. The parsing layer is isolated in a single
method (`parse_product`) so the scraper can be re-pointed at a different store by
changing selectors only, without touching the crawl logic.

> Demo target: [books.toscrape.com](https://books.toscrape.com) — a public sandbox
> intended for scraping practice.

## Features

- Automatic pagination (follows the "next" link until the catalogue ends)
- Polite crawling with a configurable delay between requests
- Session reuse and a realistic `User-Agent`
- Encoding-safe price parsing via regex (handles currency symbols)
- Typed data model (`dataclass`) for clean, predictable output
- Structured logging and a proper CLI (`argparse`)
- Dual export: CSV + Excel (`.xlsx`)

## Install

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Scrape the entire catalogue
python scraper.py

# Limit to the first 5 pages, 1s between requests
python scraper.py --max-pages 5 --delay 1.0

# Custom output paths
python scraper.py --csv data/books.csv --excel data/books.xlsx
```

| Flag | Default | Description |
|------|---------|-------------|
| `--max-pages` | all | Limit number of listing pages |
| `--delay` | `0.5` | Seconds between requests |
| `--csv` | `output/products.csv` | CSV output path |
| `--excel` | `output/products.xlsx` | Excel output path |

## Sample output

See [`sample_output/products_sample.csv`](sample_output/products_sample.csv).

```
title,price,currency,rating,availability,product_url
A Light in the Attic,51.77,£,3,In stock,https://books.toscrape.com/...
Tipping the Velvet,53.74,£,1,In stock,https://books.toscrape.com/...
```

## Adapting to a real store

1. Update `BASE_URL` / `CATALOGUE_URL`.
2. Adjust the CSS selectors in `parse_product` and the "next page" selector in `scrape`.
3. Review the target site's `robots.txt` and Terms of Service before running.

## License

MIT
