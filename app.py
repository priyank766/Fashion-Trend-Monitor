import streamlit as st
import pandas as pd
import subprocess
import os
import glob
from PIL import Image

st.set_page_config(layout="wide")

st.title("AI Fashion Trend Monitor")

st.sidebar.header("Controls")

hashtags_input = st.sidebar.text_input(
    "Enter hashtags (comma-separated)", "summer,winter,fashion"
)
num_posts_input = st.sidebar.number_input(
    "Number of posts to scrape per hashtag", min_value=10, max_value=200, value=100
)
max_scrape_time_input = st.sidebar.number_input(
    "Maximum scrape time (seconds)", min_value=60, max_value=7200, value=3600
)

run_pipeline = st.sidebar.button("Run Analysis Pipeline")


def run_script(command, step_name):
    output = ""
    error = ""
    with st.spinner(f"Running: {step_name}..."):
        process = subprocess.run(command, capture_output=True, text=True, shell=True)
        output = process.stdout
        error = process.stderr

    if process.returncode != 0:
        st.error(f"An error occurred during {step_name}:")
        st.code(error, language="text")
        return False, output
    else:
        st.success(f"{step_name} complete!")
        with st.expander(f"See {step_name} logs"):
            st.code(output, language="text")
        return True, output


if run_pipeline:
    hashtags = [h.strip() for h in hashtags_input.split(",")]

    st.info("Starting the analysis pipeline...")

    # --- 1. Scraping ---
    scraper_command = f"python scraper.py --hashtags {' '.join(hashtags)} --num_posts {num_posts_input} --max_scrape_time {max_scrape_time_input}"
    success, _ = run_script(scraper_command, "Step 1/6: Scraping")
    if not success:
        st.stop()

    # --- 2. Cleaning ---
    success, _ = run_script("python clean_data.py", "Step 2/6: Cleaning data")
    if not success:
        st.stop()

    # --- 3. Feature Extraction ---
    success, _ = run_script(
        "python feature_extraction.py", "Step 3/6: Extracting features"
    )
    if not success:
        st.stop()

    # --- 4. Trend Aggregation ---
    success, _ = run_script(
        "python trend_aggregation.py", "Step 4/6: Aggregating trends"
    )
    if not success:
        st.stop()

    # --- 5. Trend Classification ---
    success, model_performance_output = run_script(
        "python trend_classification.py", "Step 5/6: Classifying trends"
    )
    if not success:
        st.stop()

    # --- 6. Visualization ---
    success, _ = run_script(
        "python visualize.py", "Step 6/6: Generating visualizations"
    )
    if not success:
        st.stop()

    st.balloons()
    st.header("Pipeline Finished!")

    # --- Display Results ---
    st.header("Results")

    tab1, tab2, tab3 = st.tabs(
        ["📊 Trend Plots", "🤖 Model Performance", "📄 Scraped Data"]
    )

    with tab1:
        st.subheader("Trend Visualization")
        output_images = glob.glob("outputs/*.png")
        if not output_images:
            st.warning("No visualization images found. Please run the pipeline.")
        else:
            for img_path in sorted(output_images):
                try:
                    image = Image.open(img_path)
                    st.image(
                        image, caption=os.path.basename(img_path), use_column_width=True
                    )
                except Exception as e:
                    st.error(f"Could not load image {img_path}: {e}")

    with tab2:
        st.subheader("Model Performance")
        if model_performance_output:
            st.code(model_performance_output, language="text")
        else:
            st.info("Run the pipeline to see model performance metrics.")

    with tab3:
        st.subheader("Cleaned & Scraped Data")
        try:
            st.write("### Sample of Cleaned Posts")
            clean_df = pd.read_csv("data/clean_posts.csv")
            st.dataframe(clean_df.head(10))

            st.write("### Aggregated Hashtag Trends")
            trends_df = pd.read_csv("data/hashtag_trends.csv")
            st.dataframe(trends_df)

        except FileNotFoundError:
            st.warning("No data files found. Please run the pipeline.")

else:
    st.info("Enter hashtags in the sidebar and click 'Run Analysis Pipeline' to start.")
