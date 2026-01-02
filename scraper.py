import pandas as pd
from selenium import webdriver
from selenium.common.exceptions import SessionNotCreatedException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
import time
import re
import os
import requests
from datetime import datetime
import concurrent.futures


def scrape_hashtag(hashtag, cookies, num_posts=100, max_scrape_time=3600):
    """
    Scrapes a single hashtag using a logged-in session, with resume and incremental saving.
    """
    options = webdriver.ChromeOptions()
    options.add_argument("--headless")

    driver = None
    try:
        driver = webdriver.Chrome(
            service=ChromeService(ChromeDriverManager().install()), options=options
        )
    except SessionNotCreatedException as e:
        print(f"Error creating driver for hashtag {hashtag}: {e}")
        return

    driver.get("https://www.instagram.com/")
    for cookie in cookies:
        driver.add_cookie(cookie)

    print(f"Scraping for hashtag: #{hashtag}")
    driver.get(f"https://www.instagram.com/explore/tags/{hashtag}/")
    time.sleep(5)

    if os.path.exists("data/raw_instagram_data.csv"):
        existing_df = pd.read_csv("data/raw_instagram_data.csv")
        scraped_links = existing_df["post_url"].tolist()
    else:
        scraped_links = []

    new_posts_scraped = 0
    start_time = time.time()

    while new_posts_scraped < num_posts and (time.time() - start_time) < max_scrape_time:
        posts = driver.find_elements(By.CSS_SELECTOR, "a[href^='/p/']")
        post_links = [post.get_attribute("href") for post in posts]
        new_post_links = [link for link in post_links if link not in scraped_links]

        for link in new_post_links:
            if new_posts_scraped >= num_posts:
                break

            driver.get(link)
            time.sleep(3)

            try:
                post_date = driver.find_element(By.CSS_SELECTOR, "time").get_attribute("datetime")
                image_element = driver.find_element(By.CSS_SELECTOR, "img[style='object-fit: cover;']")
                caption = image_element.get_attribute("alt")

                likes = "Not available"
                comments = "Not available"
                try:
                    meta_description = driver.find_element(
                        By.XPATH, "//meta[@property='og:description']"
                    ).get_attribute("content")

                    likes_match = re.search(r"([\d,K]+)\s+likes", meta_description)
                    if likes_match:
                        likes_str = likes_match.group(1)
                        if "K" in likes_str:
                            likes = int(float(likes_str.replace("K", "")) * 1000)
                        else:
                            likes = int(likes_str.replace(",", ""))

                    comments_match = re.search(r"([\d,]+)\s+comments", meta_description)
                    if comments_match:
                        comments = int(comments_match.group(1).replace(",", ""))

                except Exception as e:
                    print(f"Could not scrape likes/comments for post {link}: {e}")

                image_url = image_element.get_attribute("src")
                image_filename = f"{link.split('/')[-2]}.jpg"
                image_path = os.path.join("data/images", image_filename)
                with open(image_path, "wb") as f:
                    f.write(requests.get(image_url).content)

                post_hashtags = re.findall(r"#(\w+)", caption)

                new_post_data = {
                    "post_date": post_date,
                    "likes": likes,
                    "comments": comments,
                    "caption": caption,
                    "hashtags": post_hashtags,
                    "image_path": image_path,
                    "post_url": link,
                    "scraped_hashtag": hashtag,
                }

                # Append to CSV
                pd.DataFrame([new_post_data]).to_csv(
                    "data/raw_instagram_data.csv", mode='a', header=not os.path.exists("data/raw_instagram_data.csv"), index=False
                )

                scraped_links.append(link)
                new_posts_scraped += 1

            except Exception as e:
                print(f"Could not scrape post {link}: {e}")

        # Scroll to load more posts
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(5)

    if driver:
        driver.quit()


def scrape_instagram(hashtags, num_posts=100, max_scrape_time=3600):
    """
    Scrapes Instagram for posts with given hashtags in parallel.
    """
    images_dir = "data/images"
    os.makedirs(images_dir, exist_ok=True)

    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    driver = webdriver.Chrome(
        service=ChromeService(ChromeDriverManager().install()), options=options
    )

    # Programmatic login
    driver.get("https://www.instagram.com/accounts/login/")
    
    username = os.environ.get("INSTAGRAM_USERNAME")
    password = os.environ.get("INSTAGRAM_PASSWORD")

    if not username or not password:
        print(
            "Error: INSTAGRAM_USERNAME and INSTAGRAM_PASSWORD environment variables not set."
        )
        driver.quit()
        return

    try:
        # Wait for the login elements to be present
        username_input = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.NAME, "username"))
        )
        password_input = driver.find_element(By.NAME, "password")

        username_input.send_keys(username)
        time.sleep(0.5)
        password_input.send_keys(password)
        time.sleep(0.5)

        login_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
        login_button.click()

        # Wait for login to complete by checking for a known element on the home page
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//a[contains(@href, '/direct/inbox/')]"))
        )
        print("Login successful.")

    except TimeoutException:
        print("Login failed: Timed out waiting for login elements or for login to complete.")
        print("Instagram may have changed their login page, or a CAPTCHA is required.")
        driver.quit()
        return
    except Exception as e:
        print(f"An unexpected error occurred during login: {e}")
        driver.quit()
        return

    cookies = driver.get_cookies()
    driver.quit()

    with concurrent.futures.ThreadPoolExecutor() as executor:
        future_to_hashtag = {
            executor.submit(scrape_hashtag, hashtag, cookies, num_posts, max_scrape_time): hashtag
            for hashtag in hashtags
        }
        for future in concurrent.futures.as_completed(future_to_hashtag):
            hashtag = future_to_hashtag[future]
            try:
                future.result()  # Wait for the thread to complete
            except Exception as exc:
                print(f"{hashtag} generated an exception: {exc}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='Scrape Instagram for hashtags.')
    parser.add_argument('--hashtags', nargs='+', default=['grwm', 'ootd'],
                        help='A list of hashtags to scrape.')
    parser.add_argument('--num_posts', type=int, default=50,
                        help='Number of posts to scrape for each hashtag.')
    parser.add_argument('--max_scrape_time', type=int, default=3600,
                        help='Maximum time to scrape in seconds.')
    args = parser.parse_args()

    scrape_instagram(args.hashtags, num_posts=args.num_posts, max_scrape_time=args.max_scrape_time)

    print(f"Scraping complete for hashtags: {args.hashtags}.")
