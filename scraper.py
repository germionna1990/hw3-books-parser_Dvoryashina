from __future__ import annotations

import time
from pathlib import Path
from typing import Dict, List

import requests
from bs4 import BeautifulSoup


def get_book_data(book_url: str) -> Dict[str, str | None]:
    """
    Return information about a single book: title, price, rating, availability,
    and description.
    """
    resp = requests.get(book_url)
    resp.encoding = "utf-8"
    soup = BeautifulSoup(resp.text, "html.parser")

    # Check for optional description block
    desc_block = soup.find("div", id="product_description")
    if desc_block:
        next_p = desc_block.find_next("p")
        description = next_p.text.strip() if next_p else None
    else:
        description = None

    return {
        "title": soup.find("h1").text,
        "price": soup.find("p", class_="price_color").text,
        "rating": soup.find("p", class_="star-rating")["class"][1],
        "availability": soup.find("p", class_="instock availability").text.strip(),
        "description": description,
    }


def scrape_books(
    is_save: bool = False,
    save_path: str | Path | None = None,
) -> List[Dict[str, str | None]]:
    """
    Собирает данные о книгах со всех страниц каталога Books to Scrape.

    Если is_save=True, сохраняет результат в файл (по умолчанию
    ``artifacts/books_data.txt`` рядом с модулем).

    Аргументы:
        is_save (bool): сохранять ли результат в файл.
        save_path (str | Path | None): путь до файла с результатом.

    Возвращает:
        list: список словарей с данными о книгах.
    """
    base_url = "http://books.toscrape.com/catalogue/page-{}.html"

    resp = requests.get(base_url.format(1), timeout=10)
    soup = BeautifulSoup(resp.text, "html.parser")

    page_text = soup.find("li", class_="current").text.strip()
    total_pages = int(page_text.split()[-1])

    all_books: List[Dict[str, str | None]] = []

    for page in range(1, total_pages + 1):
        url = base_url.format(page)
        print(f"Парсим страницу {page}/{total_pages}: {url}")

        try:
            resp = requests.get(url, timeout=10)
            soup = BeautifulSoup(resp.text, "html.parser")
        except Exception as exc:  # pragma: no cover - defensive logging
            print(f"Ошибка загрузки {url}: {exc}")
            continue

        links = soup.select("h3 a")

        for link in links:
            book_url = "http://books.toscrape.com/catalogue/" + link["href"].replace("../../", "")
            try:
                book_data = get_book_data(book_url)
                all_books.append(book_data)
            except Exception as exc:  # pragma: no cover - defensive logging
                print(f"Ошибка при парсинге {book_url}: {exc}")
                continue

        time.sleep(1)

    print(f"Всего собрано книг: {len(all_books)}")

    if is_save:
        if save_path is None:
            module_dir = Path(__file__).resolve().parent
            save_path = module_dir / "artifacts" / "books_data.txt"
        save_path = Path(save_path)
        save_path.parent.mkdir(parents=True, exist_ok=True)
        with save_path.open("w", encoding="utf-8") as file:
            for book in all_books:
                file.write(str(book) + "\n")

    return all_books


__all__ = ["get_book_data", "scrape_books"]
