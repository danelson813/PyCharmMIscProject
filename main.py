import httpx
from dataclasses import dataclass, asdict
import csv
from selectolax.parser import HTMLParser
from pathlib import Path


@dataclass
class Product:
    name: str
    price: float
    link: str


def get_html(page: int) -> HTMLParser:
    url = f"https://books.toscrape.com/catalogue/page-{page}.html"
    response = httpx.get(url)
    return HTMLParser(response.text)


def parse(html):
    products = html.css("article.product_pod")
    results = []
    base = "https://books.toscrape.com/catalogue/"
    for item in products:
        new_item = Product(
            name=item.css_first("img.thumbnail").attributes["alt"],
            price=float(item.css_first(".price_color").text()[1:]),
            link=base + item.css_first("h3 a").attributes["href"],
        )
        results.append(asdict(new_item))
    return results


def to_csv(results):
    """
    Appends a list of dictionaries (results) to 'products.csv'.
    Writes the header row only if the file does not already exist.
    """

    filepath = Path("products.csv")
    # 1. Check if the file exists BEFORE opening it.
    file_exists = filepath.exists()

    # 2. Open the file in append mode ("a").
    # Use newline="" to prevent extra blank rows.
    # Use encoding="utf-8" for good practice with data.
    with open(filepath, "a", newline="", encoding="utf-8") as f:
        fieldnames = ["name", "price", "link"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)

        # 3. Conditional Header Write:
        # Write the header only on the first run.
        if not file_exists:
            writer.writeheader()

        # 4. Write the data rows.
        writer.writerows(results)


def main():
    for x in range(1, 51):
        html = get_html(x)
        results = parse(html)
        to_csv(results)


if __name__ == "__main__":
    main()
