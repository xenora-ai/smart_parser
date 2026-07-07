# job_processing.py
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from bs4 import BeautifulSoup
import cloudscraper

import json
import csv

import time


filename = "job_data.csv"


def load_jobs():
    with open('sources_config.json', 'r') as config_file:
        sources = json.load(config_file)

    html_sources = []

    chrome_options = webdriver.ChromeOptions()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--window_size=1920,1080")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

    driver = webdriver.Chrome(options=chrome_options)

    for source in sources:
        driver.get(source["endpoint"])

        time.sleep(3)

        print("Проскролюємо трохи вниз для активації скриптів сайту...")
        driver.execute_script("window.scrollBy(0, 600);")

        time.sleep(2)

        for i in range(3):
            more_btn = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "button[nfjloadmore]"))
            )

            try:
                driver.find_element(By.TAG_NAME, "body").click()
                print("Зроблено клік по сторінці для зняття фокусу з поп-апів")
                time.sleep(2)
            except Exception:
                pass

            try:
                print("Тицяємо кнопку...")
                more_btn.click()
            except Exception:
                print(f"Звичайний клік не спрацював на ітерації {i + 1}, пробуємо через JS...")
                driver.execute_script("arguments[0].click();", more_btn)
            time.sleep(3)

        html_sources.append(driver.page_source)
    driver.quit()
    return html_sources


def get_job_links():
    html_sources = load_jobs()

    job_links = []

    for html_source in html_sources:
        soup = BeautifulSoup(html_source, "html.parser")
        cards = soup.find_all("a", class_="posting-list-item")

        for card in cards:
            href = card.get('href')
            if href:
                full_url = href if href.startswith("http") else f"https://nofluffjobs.com{href}"
                job_links.append(full_url)

    print(f"Знайдено {len(job_links)} посилань на вакансії. Переходимо до швидкого збору деталей...")

    return job_links


def get_jobs():
    job_links = get_job_links()

    scraper = cloudscraper.create_scraper()

    with open(filename, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        writer.writerow(["Raw Description", "Link"])

        for link in job_links:
            try:
                response = scraper.get(link)

                if response.status_code == 200:
                    inner_soup = BeautifulSoup(response.text, "html.parser")

                    for tag in inner_soup(["script", "style"]):
                        tag.extract()

                    raw_job_description = inner_soup.get_text().strip()

                    print(f"Успішно змапив вакансію: {link}.")
                    print(f"Довжина опису для LLM (raw): {len(raw_job_description)}.\n---")

                    writer.writerow([raw_job_description, link])

                    time.sleep(0.5)
            except Exception as e:
                print(f"Помилка при скрапінгу {link}: {e}")
