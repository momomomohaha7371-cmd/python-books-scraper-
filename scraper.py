import requests
from bs4 import BeautifulSoup
import pandas as pd
import psycopg2

BASE_URL = "https://books.toscrape.com/catalogue/page-{}.html"

def scrape_books(pages=3):
    books = []
    for page in range(1, pages + 1):
        url = BASE_URL.format(page)
        response = requests.get(url)
        soup = BeautifulSoup(response.text, "html.parser")
        for item in soup.select("article.product_pod"):
            title = item.h3.a["title"]
            price = item.select_one("p.price_color").text.strip()
            rating = item.select_one("p.star-rating")["class"][1]
            books.append({"title": title, "price": price, "rating": rating})
    return books

def save_to_csv(books, filename="books.csv"):
    df = pd.DataFrame(books)
    df.to_csv(filename, index=False, encoding="utf-8")
    print(f"Saved {len(books)} books to {filename}")

def save_to_postgres(books):
    try:
        conn = psycopg2.connect(
            dbname="your_db", user="your_user",
            password="your_password", host="localhost", port="5432"
        )
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id SERIAL PRIMARY KEY,
                title TEXT,
                price TEXT,
                rating TEXT
            );
        """)
        for b in books:
            cur.execute(
                "INSERT INTO books (title, price, rating) VALUES (%s, %s, %s);",
                (b["title"], b["price"], b["rating"])
            )
        conn.commit()
        cur.close()
        conn.close()
        print("Saved to PostgreSQL successfully.")
    except Exception as e:
        print(f"PostgreSQL save skipped: {e}")

if __name__ == "__main__":
    data = scrape_books(pages=3)
    save_to_csv(data)
    save_to_postgres(data)