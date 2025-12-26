import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import os
import glob

BASE_URL = ""

DATA_DIR = "data"
PAGES_DIR = f"{DATA_DIR}/pages"
RAW_DIR = f"{DATA_DIR}/raw_text"

os.makedirs(PAGES_DIR, exist_ok=True)
os.makedirs(RAW_DIR, exist_ok=True)

visited = set()


def is_internal(url):
    return urlparse(url).netloc == urlparse(BASE_URL).netloc


def crawl_site(url):
    if url in visited:
        return
    visited.add(url)

    print(f"Crawling: {url}")
    try:
        r = requests.get(url, timeout=10)
    except Exception:
        return

    if r.status_code != 200:
        return

    soup = BeautifulSoup(r.text, "lxml")

    filename = url.replace("https://", "").replace("/", "_") + ".html"
    with open(os.path.join(PAGES_DIR, filename), "w", encoding="utf-8") as f:
        f.write(r.text)

    for a in soup.find_all("a", href=True):
        link = urljoin(url, a["href"])
        if is_internal(link):
            crawl_site(link)


def extract_company_intro():
    texts = []

    for file in glob.glob(f"{PAGES_DIR}/*.html"):
        with open(file, encoding="utf-8") as f:
            soup = BeautifulSoup(f, "lxml")
            for p in soup.find_all("p"):
                txt = p.get_text(strip=True)
                if len(txt) > 120:
                    texts.append(txt)

    with open(f"{RAW_DIR}/company_intro.txt", "w", encoding="utf-8") as f:
        f.write("\n\n".join(texts))


def extract_products():
    keywords = []
    products = []

    for file in glob.glob(f"{PAGES_DIR}/*.html"):
        with open(file, encoding="utf-8") as f:
            soup = BeautifulSoup(f, "lxml")
            for h in soup.find_all(["h1", "h2", "h3"]):
                text = h.get_text(strip=True).lower()
                if any(k in text for k in keywords):
                    products.append(h.get_text(strip=True))

    with open(f"{RAW_DIR}/products.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(sorted(set(products))))


def extract_key_people():
    roles = ["diretor", "ceo", "cto", "presidente", "gerente", "head"]
    people = []

    for file in glob.glob(f"{PAGES_DIR}/*.html"):
        with open(file, encoding="utf-8") as f:
            soup = BeautifulSoup(f, "lxml")
            for tag in soup.find_all(["strong", "h3", "h4"]):
                txt = tag.get_text(strip=True)
                if any(r in txt.lower() for r in roles):
                    people.append(txt)

    with open(f"{RAW_DIR}/key_people.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(sorted(set(people))))


def extract_clients():
    clients = []

    for file in glob.glob(f"{PAGES_DIR}/*.html"):
        with open(file, encoding="utf-8") as f:
            soup = BeautifulSoup(f, "lxml")
            for img in soup.find_all("img", alt=True):
                alt = img["alt"].strip()
                if 2 < len(alt) < 40:
                    clients.append(alt)

    with open(f"{RAW_DIR}/clients.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(sorted(set(clients))))


def run():
    crawl_site(BASE_URL)
    extract_company_intro()
    extract_products()
    extract_key_people()
    extract_clients()
    print("Scraping finalizado com sucesso.")


if __name__ == "__main__":
    run()
