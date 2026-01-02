import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def create_individual_hashtag_report(hashtag_df, hashtag, output_dir):
    """Creates a detailed report for a single hashtag."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
    fig.suptitle(f'AI Fashion Trend Report for #{hashtag}', fontsize=20, weight='bold')

    # Trendline plot
    sns.lineplot(ax=ax1, data=hashtag_df, x='post_date', y='post_count', color='black', marker='o', label='Post Count')
    trend_colors = {'Rising': 'green', 'Stable': 'blue', 'Falling': 'red'}
    for trend, color in trend_colors.items():
        trend_data = hashtag_df[hashtag_df['predicted_trend'] == trend]
        ax1.scatter(trend_data['post_date'], trend_data['post_count'], color=color, label=trend, s=100, zorder=5)
    ax1.set_title('Post Count and Trend Over Time', fontsize=16)
    ax1.set_xlabel('Date')
    ax1.set_ylabel('Post Count')
    ax1.legend()
    ax1.tick_params(axis='x', rotation=45)

    # Donut chart and stats
    trend_counts = hashtag_df['predicted_trend'].value_counts()
    for trend in ['Rising', 'Stable', 'Falling']:
        if trend not in trend_counts:
            trend_counts[trend] = 0
    trend_counts = trend_counts.reindex(['Rising', 'Stable', 'Falling'])
    
    ax2.pie(trend_counts, labels=trend_counts.index, autopct='%1.1f%%', startangle=90,
            colors=[trend_colors[key] for key in trend_counts.index], wedgeprops=dict(width=0.3))
    
    centre_circle = plt.Circle((0,0),0.70,fc='white')
    ax2.add_artist(centre_circle)

    total_posts = hashtag_df['post_count'].sum()
    avg_likes = hashtag_df['avg_likes'].mean()
    avg_comments = hashtag_df['avg_comments'].mean()
    stats_text = (f"Total Posts: {total_posts}\n"
                  f"Avg. Likes: {avg_likes:.2f}\n"
                  f"Avg. Comments: {avg_comments:.2f}")
    ax2.text(0, 0, stats_text, ha='center', va='center', fontsize=12, weight='bold')
    ax2.set_title('Trend Distribution & Stats', fontsize=16)

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    output_file = os.path.join(output_dir, f'report_#{hashtag}.png')
    plt.savefig(output_file)
    plt.close()
    print(f"Individual report for #{hashtag} saved to {output_file}")

def create_comparison_report(df, output_dir):
    """Creates a report comparing all hashtags."""
    fig = plt.figure(figsize=(20, 12))
    gs = fig.add_gridspec(2, 2)
    fig.suptitle('Hashtag Comparison Report', fontsize=24, weight='bold')

    # Overall Trend Distribution
    ax1 = fig.add_subplot(gs[0, 0])
    sns.countplot(ax=ax1, data=df, x='predicted_trend', order=['Rising', 'Stable', 'Falling'], palette='viridis')
    ax1.set_title('Overall Trend Distribution', fontsize=18)

    # Comparison Trendline
    ax2 = fig.add_subplot(gs[0, 1])
    sns.lineplot(ax=ax2, data=df, x='post_date', y='post_count', hue='scraped_hashtag')
    ax2.set_title('Post Count Over Time', fontsize=18)
    ax2.tick_params(axis='x', rotation=45)

    # Grouped Bar Chart for Stats
    stats_df = df.groupby('scraped_hashtag').agg(
        total_posts=('post_count', 'sum'),
        avg_likes=('avg_likes', 'mean'),
        avg_comments=('avg_comments', 'mean')
    ).reset_index()
    
    melted_stats = stats_df.melt(id_vars='scraped_hashtag', var_name='stat', value_name='value')
    
    ax3 = fig.add_subplot(gs[1, :])
    sns.barplot(ax=ax3, data=melted_stats, x='scraped_hashtag', y='value', hue='stat')
    ax3.set_title('Comparison of Key Statistics', fontsize=18)
    ax3.set_yscale('log') # Use log scale for better visualization if values are very different
    
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    output_file = os.path.join(output_dir, 'comparison_report.png')
    plt.savefig(output_file)
    plt.close()
    print(f"Comparison report saved to {output_file}")


def visualize_trends():
    input_file = 'data/predicted_trends.csv'
    output_dir = 'outputs'

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    df = pd.read_csv(input_file)
    df['post_date'] = pd.to_datetime(df['post_date'])

    # Create individual reports
    for hashtag in df['scraped_hashtag'].unique():
        hashtag_df = df[df['scraped_hashtag'] == hashtag]
        create_individual_hashtag_report(hashtag_df, hashtag, output_dir)

    # Create comparison report
    create_comparison_report(df, output_dir)

if __name__ == '__main__':
    visualize_trends()
