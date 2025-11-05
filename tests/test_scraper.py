from pathlib import Path
import sys

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import scraper


class DummyResponse:
    def __init__(self, text: str) -> None:
        self.text = text
        self.encoding = None


def test_get_book_data_returns_expected_fields(monkeypatch):
    book_html = """
    <html>
      <body>
        <h1>Example Book</h1>
        <p class="price_color">£51.77</p>
        <p class="star-rating Three"></p>
        <p class="instock availability">
            In stock (20 available)
        </p>
        <div id="product_description"></div>
        <p>Just a test description.</p>
      </body>
    </html>
    """

    def fake_get(url, timeout=None):
        return DummyResponse(book_html)

    monkeypatch.setattr(scraper.requests, "get", fake_get)

    data = scraper.get_book_data("http://example.com/book")

    assert data == {
        "title": "Example Book",
        "price": "£51.77",
        "rating": "Three",
        "availability": "In stock (20 available)",
        "description": "Just a test description.",
    }


def test_get_book_data_handles_missing_description(monkeypatch):
    book_html = """
    <html>
      <body>
        <h1>No Description Book</h1>
        <p class="price_color">£10.00</p>
        <p class="star-rating One"></p>
        <p class="instock availability">
            In stock (5 available)
        </p>
      </body>
    </html>
    """

    def fake_get(url, timeout=None):
        return DummyResponse(book_html)

    monkeypatch.setattr(scraper.requests, "get", fake_get)

    data = scraper.get_book_data("http://example.com/book")

    assert data["description"] is None
    assert data["availability"] == "In stock (5 available)"


def test_scrape_books_collects_all_pages_and_saves(monkeypatch, tmp_path):
    page_html = """
    <html>
      <body>
        <li class="current">Page 1 of 1</li>
        <article class="product_pod">
          <h3><a href="../../book_1/index.html">Book 1</a></h3>
        </article>
        <article class="product_pod">
          <h3><a href="../../book_2/index.html">Book 2</a></h3>
        </article>
      </body>
    </html>
    """

    book_htmls = {
        "http://books.toscrape.com/catalogue/book_1/index.html": """
        <html>
          <body>
            <h1>Book 1</h1>
            <p class="price_color">£20.00</p>
            <p class="star-rating Two"></p>
            <p class="instock availability">
              In stock (8 available)
            </p>
            <div id="product_description"></div>
            <p>First book description.</p>
          </body>
        </html>
        """,
        "http://books.toscrape.com/catalogue/book_2/index.html": """
        <html>
          <body>
            <h1>Book 2</h1>
            <p class="price_color">£30.00</p>
            <p class="star-rating Four"></p>
            <p class="instock availability">
              In stock (3 available)
            </p>
            <div id="product_description"></div>
            <p>Second book description.</p>
          </body>
        </html>
        """,
    }

    def fake_get(url, timeout=None):
        if "page-" in url:
            return DummyResponse(page_html)
        try:
            return DummyResponse(book_htmls[url])
        except KeyError as exc:  # pragma: no cover - helps debug missing URLs
            raise AssertionError(f"Unexpected URL requested: {url}") from exc

    monkeypatch.setattr(scraper.requests, "get", fake_get)
    monkeypatch.setattr(scraper.time, "sleep", lambda _: None)

    target_path = tmp_path / "artifacts" / "books_data.txt"
    books = scraper.scrape_books(is_save=True, save_path=target_path)

    assert len(books) == 2
    assert {book["title"] for book in books} == {"Book 1", "Book 2"}

    assert target_path.exists()
    assert len(target_path.read_text(encoding="utf-8").strip().splitlines()) == 2
