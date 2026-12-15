import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
BASE_URL = "https://books.toscrape.com/catalogue/page-{}.html"

books = []

for page in range(1, 26):  # 25 pages x 20 books = 500 records
    url = BASE_URL.format(page)
    resp = requests.get(url, timeout=15)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    for card in soup.select("article.product_pod"):
        title = card.h3.a["title"].strip()
        price_raw = card.select_one("p.price_color").get_text(strip=True)
        # Strip encoding artifacts/currency symbol to store clean numeric price
        price_gbp = float("".join(ch for ch in price_raw if ch.isdigit() or ch == "."))
        rating_word = card.select_one("p.star-rating")["class"][1]
        rating = RATING_MAP.get(rating_word, 0)
        availability = card.select_one("p.instock.availability").get_text(strip=True)

        books.append({
            "Title": title,
            "Price_GBP": price_gbp,
            "Rating_Out_Of_5": rating,
            "Availability": availability,
            "Source_Page": page
        })
    time.sleep(0.3)  # Polite crawl delay

df = pd.DataFrame(books)

with pd.ExcelWriter("books_500_clean.xlsx", engine="openpyxl") as writer:
    df.to_excel(writer, sheet_name="Books_Data", index=False)
    ws = writer.sheets["Books_Data"]
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for col in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 55)

print(f"Saved {len(df)} rows to books_500_clean.xlsx")