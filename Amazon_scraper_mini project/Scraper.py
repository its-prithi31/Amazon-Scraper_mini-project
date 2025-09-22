import time
import csv
import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9"
}

def get_html_selenium(url):
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument(f"user-agent={HEADERS['User-Agent']}")
    driver = webdriver.Chrome(options=chrome_options)
    driver.get(url)
    time.sleep(3)  # Wait for JS to load
    html = driver.page_source
    driver.quit()
    return html

def parse_products(html):
    soup = BeautifulSoup(html, "html.parser")
    products = []
    for item in soup.select('.s-result-item[data-asin]'):
        name = item.select_one('h2 span')
        price_whole = item.select_one('.a-price-whole')
        price_frac = item.select_one('.a-price-fraction')
        rating = item.select_one('.a-icon-alt')
        reviews = item.select_one('.a-size-base.s-underline-text')
        image = item.select_one('img.s-image')
        link = item.select_one('h2 a')

        # Handle price
        if price_whole:
            price = price_whole.text.strip()
            if price_frac:
                price += "." + price_frac.text.strip()
        else:
            price = ""

        # Add to list
        products.append({
            "Name": name.text.strip() if name else "",
            "Price": price,
            "Rating": rating.text.strip() if rating else "",
            "Reviews": reviews.text.strip() if reviews else "",
            "Image URL": image['src'] if image else "",
            "Product Link": f"https://www.amazon.in{link['href']}" if link else ""
        })
    return products

def scrape_amazon(search_query, pages=1):
    all_products = []
    for page in range(1, pages + 1):
        url = f"https://www.amazon.in/s?k={search_query}&page={page}"
        html = get_html_selenium(url)
        if html:
            products = parse_products(html)
            all_products.extend(products)
            print(f"Scraped page {page}, found {len(products)} products.")
            time.sleep(2)
        else:
            print(f"Stopping at page {page}, no HTML returned.")
            break
    return all_products

def save_to_csv(products, filename):
    df = pd.DataFrame(products)
    df.to_csv(filename, index=False, encoding="utf-8-sig", quoting=csv.QUOTE_ALL)
    print(f"Saved {len(products)} products to {filename}")

if __name__ == "__main__":
    query = input("Enter product search query: ").replace(' ', '+')
    num_pages = int(input("Enter number of pages to scrape: "))
    products = scrape_amazon(query, num_pages)
    save_to_csv(products, "amazon_products.csv")
