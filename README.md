# 🧠 AI Fashion Trend Monitor 

## 🎯 Objective

Build a  *AI Fashion Trend Monitor* — a system that:

* Scrapes a **small number of Instagram fashion posts** using Selenium.
* Analyzes **visual, textual, and engagement features** to identify which hashtags are trending.
* Uses basic ML to **classify** whether a trend is *Rising*, *Stable*, or *Falling*.
* Outputs results as simple CSV summaries and matplotlib visualizations.

This demo uses **small-scale data** (e.g. ~100–300 posts from 2–3 hashtags) to showcase the full concept **end-to-end**.

---

## ⚙️ Tools & Frameworks

| Layer                  | Tools / Libraries                                       | Purpose                                                              |
| ---------------------- | ------------------------------------------------------- | -------------------------------------------------------------------- |
| **Scraping**           | `selenium`, `datetime`                                  | Fetch posts/reels, capture timestamp, likes, caption, hashtags       |
| **Data Handling**      | `pandas`, `csv`                                         | Store, clean, and manipulate data locally                            |
| **Feature Extraction** | `transformers`, `sentence-transformers`, `PIL`, `torch` | Generate embeddings from captions and images                         |
| **ML Model**           | `scikit-learn`                                          | Train simple classifier (e.g., Logistic Regression or Random Forest) |
| **Visualization**      | `matplotlib`, `seaborn`                                 | Display trendline plots and label distribution                       |
| **Storage**            | Local files (`.csv`, `.pkl`)                            | Save datasets and model outputs                                      |

---

## 🧩 Step-by-Step Development Flow

### 🪜 Step 1: Data Collection (Instagram Scraper)

**Goal:** Gather fashion-related Instagram posts and basic engagement stats.

**Tools:**

* `selenium` — for scraping hashtags (e.g., `#streetwear`, `#ootd`, `#vintagefashion`)
* `datetime` — to capture scrape time and post dates

**Process:**

1. Use Selenium to automate a web browser to fetch posts for a few fashion hashtags.
2. Collect:

   * `post_date`, `likes`, `comments`, `caption`, `hashtags`, `image_url`
3. Store as `data/raw_instagram_data.csv`

**Output:**
A CSV file with each row as a post and columns for metadata and content.

---

### 🧼 Step 2: Data Cleaning & Filtering

**Goal:** Clean raw scraped data to make it usable for feature extraction.

**Tools:**

* `pandas` for filtering and structuring
* `re` (regex) for text cleanup

**Steps:**

1. Remove posts without captions or hashtags.
2. Normalize text (remove emojis, links, excessive whitespace).
3. Keep only top `N` hashtags per post (e.g., top 5).
4. Save cleaned data to `data/clean_posts.csv`.

**Output:**
Structured CSV ready for feature extraction and analysis.

---

### 🎨 Step 3: Feature Extraction

**Goal:** Convert post data into numeric features usable by ML models.

**Tools:**

* `sentence-transformers` (`all-MiniLM-L6-v2`) for caption embeddings
* `CLIP` (via `openai/clip-vit-base-patch32`) for image embeddings
* `pandas`, `numpy` for combining features

**Features Extracted:**

| Feature Type   | Example                                                      |
| -------------- | ------------------------------------------------------------ |
| **Textual**    | Caption embeddings (semantic representation of fashion text) |
| **Visual**     | CLIP image embeddings                                        |
| **Engagement** | Likes, comments (normalized)                                 |
| **Temporal**   | Post age in days, weekday vs weekend                         |

Combine all into `data/features.csv`.

---

### 📊 Step 4: Trend Aggregation

**Goal:** Aggregate post-level data by hashtag and time window (e.g., daily).

**Process:**

1. Group by `hashtag` and `date`.
2. Calculate:

   * Avg. likes/comments per day
   * Number of posts per hashtag
   * Change in volume vs previous day

**Output:**
`data/hashtag_trends.csv` with columns like:

```
hashtag | date | post_count | avg_likes | avg_comments | change_ratio
```

---

### 🤖 Step 5: Trend Classification

**Goal:** Predict if a hashtag’s trend is **Rising**, **Stable**, or **Falling**.

**Tools:**

* `scikit-learn` (`RandomForestClassifier`, `train_test_split`, `StandardScaler`)

**Process:**

1. Define trend labels:

   * Rising → `change_ratio > 0.3`
   * Stable → `-0.3 <= change_ratio <= 0.3`
   * Falling → `change_ratio < -0.3`
2. Train model using aggregated features:

   ```
   X = [avg_likes, avg_comments, post_count, change_ratio]
   y = [trend_label]
   ```
3. Evaluate with accuracy score and confusion matrix.
4. Save model as `models/trend_classifier.pkl`.

**Output:**
Model predictions for each hashtag over time stored in `data/predicted_trends.csv`.

---

### 📈 Step 6: Visualization

**Goal:** Show which fashion trends are rising or falling.

**Tools:**

* `matplotlib`, `seaborn`

**Charts:**

1. **Trend Line** – post count over time per hashtag
2. **Bar Chart** – number of rising vs falling trends
3. **Top 3 Hashtags** – growth visualization

**Output:**
Display on a local Streamlit page or save as PNGs in `/outputs/`.

---

### 📅 Step 7: Demo Run (Simplified)

Run the pipeline sequentially for a demo:

1. Scrape 100–200 posts for 3 hashtags
2. Run cleaning + feature extraction
3. Train simple classifier on aggregated trends
4. Show visual trendlines and predicted trend labels

---

## 🗂️ Folder Structure

```
ai-fashion/
├── data/
│   ├── raw_instagram_data.csv
│   ├── clean_posts.csv
│   ├── features.csv
│   └── hashtag_trends.csv
│
├── models/
│   └── trend_classifier.pkl
│
├── outputs/
│   ├── trend_summary.csv
│   ├── trendline_plot.png
│   └── top_hashtags.png
```

---

