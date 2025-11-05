
# Books Parser (HW3 MFTI)

## Цель проекта
Проект собирает данные обо всех книгах с сайта [Books to Scrape](http://books.toscrape.com)  
и сохраняет их в текстовый файл.  
Также реализован автоматический запуск парсинга по расписанию и простые автотесты.

---

## Как запустить проект

1. Клонировать репозиторий или скачать папку проекта.
2. Создать виртуальное окружение 

python3 -m venv venv
source venv/bin/activate 

3. Установить зависимости:
pip install -r requirements.txt

4. Запустить основной скрипт:
python scraper.py

5. Чтобы сохранить результат в файл:
python -c "import scraper; scraper.scrape_books(is_save=True)"

## Структура проекта
nginx
Копировать код
HW3 Dvoryashina/
├── artifacts/              # Результаты парсинга (books_data.txt)
├── notebooks/              # Jupyter ноутбук с выполненными ячейками
├── tests/                  # Автотесты на pytest
├── scraper.py              # Основной скрипт парсера
├── requirements.txt        # Список зависимостей
├── README.md               # Описание проекта
└── .gitignore              # Исключаемые файлы

## Используемые библиотеки

Библиотека	Назначение
requests	Загрузка HTML-страниц с сайта
beautifulsoup4	Парсинг HTML и извлечение данных
schedule	Автоматический запуск парсинга по времени
pytest	Автоматическое тестирование функций
time	Управление задержками между запросами
pathlib	Работа с путями и файлами

## Тестирование
Для проверки корректности функций выполните:
pytest -v
Тесты находятся в папке tests/ и проверяют:

- корректность типа возвращаемых данных (dict, list);
- наличие нужных ключей (title, price, rating, и т.д.);
- корректность работы парсера при переходе по страницам.

## Результат работы
После запуска создаётся файл `artifacts/books_data.txt`,  
где каждая строка — словарь с данными о книге:

{
  "title": "A Light in the Attic",
  "price": "£51.77",
  "rating": "Three",
  "availability": "In stock (22 available)",
  "description": "It's hard to imagine a world without..."
}
Автор: Irina Dvoryashina
МФТИ, 2025
