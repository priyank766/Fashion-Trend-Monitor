import pandas as pd
import re

def clean_data(input_file='data/raw_instagram_data.csv', output_file='data/clean_posts.csv'):
    """
    Cleans the raw Instagram data.

    Args:
        input_file (str): The path to the raw data file.
        output_file (str): The path to save the cleaned data.
    """
    df = pd.read_csv(input_file)

    # Remove posts without captions or hashtags
    df.dropna(subset=['caption', 'hashtags'], inplace=True)

    # Normalize text
    df['caption'] = df['caption'].apply(lambda x: re.sub(r'[\U00010000-\U0010ffff]', '', x)) # remove emojis
    df['caption'] = df['caption'].apply(lambda x: re.sub(r'http\S+', '', x)) # remove links
    df['caption'] = df['caption'].apply(lambda x: ' '.join(x.split())) # remove excessive whitespace

    # Keep top 5 hashtags
    df['hashtags'] = df['hashtags'].apply(lambda x: x.strip("[]").replace("'", "").split(", ")[:5])

    # Clean likes and comments
    df['likes'] = pd.to_numeric(df['likes'].replace('Not available', pd.NA), errors='coerce')
    df['comments'] = pd.to_numeric(df['comments'].replace('Not available', pd.NA), errors='coerce')
    df.fillna({'likes': 0, 'comments': 0}, inplace=True)
    df['likes'] = df['likes'].astype(int)
    df['comments'] = df['comments'].astype(int)

    df.to_csv(output_file, index=False)
    print(f"Cleaned data saved to {output_file}")

if __name__ == '__main__':
    clean_data()
