import os
import time
import requests
from bs4 import BeautifulSoup
import json

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

DIVAR_URL = "https://divar.ir/s/mashhad/buy-residential?q=قاسم%20آباد"

MIN_PRICE = 2500000000
MAX_PRICE = 3500000000
MIN_AGE = 10
MAX_AGE = 17

sent_posts = set()

def send_telegram_message(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {
        "chat_id": CHAT_ID,
        "text": text
    }
    try:
        requests.post(url, data=data)
    except:
        pass

def fetch_divar():
    html = requests.get(DIVAR_URL).text
    soup = BeautifulSoup(html, "html.parser")

    script = soup.find("script", {"id": "__NEXT_DATA__"})
    data = json.loads(script.text)

    try:
        posts = data["props"]["pageProps"]["initialProps"]["data"]["web_widgets"]["post_list"]
    except:
        return []

    results = []
    for post in posts:
        token = post.get("token")
        title = post.get("title")
        desc = post.get("description")
        url = f"https://divar.ir/v/{token}"

        price = post.get("price")
        if not price or price < MIN_PRICE or price > MAX_PRICE:
            continue

        age = post.get("building_age")
        if not age or age < MIN_AGE or age > MAX_AGE:
            continue

        if token in sent_posts:
            continue

        sent_posts.add(token)
        results.append(f"🏠 {title}\n💰 قیمت: {price:,}\n⌛ سن بنا: {age}\n🔗 {url}")

    return results

send_telegram_message("ربات فعال شد ✔️")

while True:
    new_posts = fetch_divar()
    for p in new_posts:
        send_telegram_message(p)

    time.sleep(60)
