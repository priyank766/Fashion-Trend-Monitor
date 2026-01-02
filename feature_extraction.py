import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer
from transformers import CLIPProcessor, CLIPModel
from PIL import Image
import torch
from datetime import datetime

def extract_features(input_file='data/clean_posts.csv', output_file='data/features.csv'):
    """
    Extracts features from the cleaned data.

    Args:
        input_file (str): The path to the cleaned data file.
        output_file (str): The path to save the features.
    """
    df = pd.read_csv(input_file)

    # Textual features
    text_model = SentenceTransformer('all-MiniLM-L6-v2')
    caption_embeddings = text_model.encode(df['caption'].tolist(), show_progress_bar=True)
    df['caption_embedding'] = list(caption_embeddings)

    # Visual features
    clip_model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
    clip_processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")

    def get_image_embedding(image_path):
        try:
            image = Image.open(image_path)
            inputs = clip_processor(images=image, return_tensors="pt")
            with torch.no_grad():
                image_features = clip_model.get_image_features(**inputs)
            return image_features.squeeze().numpy()
        except Exception as e:
            print(f"Could not process image {image_path}: {e}")
            return None

    df['image_embedding'] = df['image_path'].apply(get_image_embedding)

    # Engagement features
    df['likes_normalized'] = (df['likes'] - df['likes'].mean()) / df['likes'].std()
    df['comments_normalized'] = (df['comments'] - df['comments'].mean()) / df['comments'].std()

    # Temporal features
    df['post_date'] = pd.to_datetime(df['post_date']).dt.tz_localize(None)
    df['post_age_days'] = (datetime.now() - df['post_date']).dt.days
    df['is_weekend'] = df['post_date'].dt.dayofweek >= 5

    df.to_csv(output_file, index=False)
    print(f"Features saved to {output_file}")

if __name__ == '__main__':
    extract_features()
