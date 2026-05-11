import time
import os
import pandas as pd
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def scrape_imdb_top_250_movies():
    print("Starting IMDb Scraper in background...")
    # Setup Chrome Options (Headless Mode enabled as required)
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("window-size=1920,1080")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
    chrome_options.add_argument("--accept-lang=en-US,en;q=0.9")

    print("Initializing Chrome WebDriver...")
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    movie_data = []

    try:
        url = "https://www.imdb.com/chart/top/"
        print(f"Navigating to {url} ...")
        driver.get(url)
        
        # Using Explicit wait to ensure the dynamic javaScript-rendered list is loaded
        print("Waiting for dynamic content to load...")
        WebDriverWait(driver, 20).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "ul.ipc-metadata-list"))
        )
        
        # Scroll the page to dynamically load all elements
        print("Scrolling the page to load all movies...")
        for i in range(1, 10):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight * " + str(i/10) + ");")
            time.sleep(1)

        print("Extracting movie data...")
        movies = driver.find_elements(By.CSS_SELECTOR, "ul.ipc-metadata-list > li")
        
        for index, movie in enumerate(movies[:250]): 
            try:
                # Title
                title_elem = movie.find_element(By.CSS_SELECTOR, ".ipc-title__text")
                title_text = title_elem.text
                if title_text and ". " in title_text:
                    title = title_text.split(". ", 1)[1]
                else:
                    title = title_text

                # Year
                metadata_items = movie.find_elements(By.CSS_SELECTOR, ".cli-title-metadata .ipc-inline-list__item")
                year = metadata_items[0].text if len(metadata_items) > 0 else "N/A"
                
                # Rating
                rating_elem = movie.find_elements(By.CSS_SELECTOR, ".ipc-rating-star--rating")
                rating = rating_elem[0].text if len(rating_elem) > 0 else "N/A"
                
                movie_data.append({
                    "Rank": index + 1,
                    "Title": title,
                    "Year": year,
                    "Rating": rating
                })
            except Exception as e:
                continue

        # Save extracted structure output to CSV for easy access and analysis
        if movie_data:
            df = pd.DataFrame(movie_data)
            output_file = "top_250_movies.csv"
            df.to_csv(output_file, index=False, encoding='utf-8')
            print(f"SUCCESS: Processed & saved {len(movie_data)} movies to '{output_file}'!")

    finally:
        print("Quitting driver...")
        driver.quit()

if __name__ == "__main__":
    scrape_imdb_top_250_movies()
