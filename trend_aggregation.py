import pandas as pd

def aggregate_trends(input_file='data/features.csv', output_file='data/hashtag_trends.csv'):
    """
    Aggregates post-level data by hashtag and time window.

    Args:
        input_file (str): The path to the features file.
        output_file (str): The path to save the aggregated trends.
    """
    df = pd.read_csv(input_file)
    df['post_date'] = pd.to_datetime(df['post_date'])

    # Group by hashtag and date
    agg_df = df.groupby(['scraped_hashtag', pd.Grouper(key='post_date', freq='D')]).agg(
        post_count=('post_url', 'count'),
        avg_likes=('likes', 'mean'),
        avg_comments=('comments', 'mean')
    ).reset_index()

    # Calculate change in volume
    agg_df['change_ratio'] = agg_df.groupby('scraped_hashtag')['post_count'].pct_change().fillna(0)

    agg_df.to_csv(output_file, index=False)
    print(f"Aggregated trends saved to {output_file}")

if __name__ == '__main__':
    aggregate_trends()
