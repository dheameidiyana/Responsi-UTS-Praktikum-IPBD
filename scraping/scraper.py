import json
import time
from datetime import datetime

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options

from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from webdriver_manager.chrome import ChromeDriverManager


def scroll_page(driver, pause=2, max_scroll=15):
    last_height = driver.execute_script(
        "return document.body.scrollHeight"
    )

    for _ in range(max_scroll):
        driver.execute_script(
            "window.scrollTo(0, document.body.scrollHeight);"
        )
        time.sleep(pause)

        new_height = driver.execute_script(
            "return document.body.scrollHeight"
        )

        if new_height == last_height:
            break

        last_height = new_height


def scrape_wired():

    options = Options()
    options.add_argument("--start-maximized")

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )

    wait = WebDriverWait(driver, 10)

    driver.get("https://www.wired.com")

    print("⏳ Loading homepage...")

    wait.until(
        EC.presence_of_element_located(
            (By.TAG_NAME, "body")
        )
    )

    scroll_page(driver)

    print("⏳ Collecting article links...")

    article_links = driver.find_elements(
        By.XPATH,
        "//a[contains(@href,'/story/')]"
    )

    visited = set()

    articles = []

    for link in article_links:

        try:

            url = link.get_attribute("href")

            if not url:
                continue

            if url in visited:
                continue

            visited.add(url)

            driver.execute_script(
                "window.open(arguments[0]);",
                url
            )

            driver.switch_to.window(
                driver.window_handles[1]
            )

            wait.until(
                EC.presence_of_element_located(
                    (By.TAG_NAME, "h1")
                )
            )

            title = driver.find_element(
                By.TAG_NAME,
                "h1"
            ).text

            description = ""

            try:
                description = driver.find_element(
                    By.XPATH,
                    "//meta[@name='description']"
                ).get_attribute("content")

            except:
                pass

            author = "By Unknown"

            try:
                author = driver.find_element(
                    By.XPATH,
                    "//a[contains(@href,'/author/')]"
                ).text

                if not author.startswith("By"):
                    author = "By " + author

            except:
                pass

            article_data = {

                "title": title,

                "url": url,

                "description": description,

                "author": author,

                "scraped_at": datetime.now().isoformat(),

                "source": "Wired.com"

            }

            print("✔", title)

            articles.append(article_data)

            driver.close()

            driver.switch_to.window(
                driver.window_handles[0]
            )

            if len(articles) >= 60:
                break

        except:

            driver.close()

            driver.switch_to.window(
                driver.window_handles[0]
            )

            continue

    driver.quit()

    return articles


def save_to_json(articles):

    data = {

        "session_id":
        f"wired_session_{datetime.now().strftime('%Y%m%d_%H%M%S')}",

        "timestamp":
        datetime.now().isoformat(),

        "articles_count":
        len(articles),

        "articles":
        articles
    }

    with open(
        "../data/raw/articles.json",
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            indent=4,
            ensure_ascii=False
        )


if __name__ == "__main__":

    articles = scrape_wired()

    save_to_json(articles)

    print(f"\n✅ Total artikel valid: {len(articles)}")