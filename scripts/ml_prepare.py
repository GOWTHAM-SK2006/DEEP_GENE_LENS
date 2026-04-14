import pandas as pd
import numpy as np
import requests
import os
from sklearn.feature_extraction.text import CountVectorizer

# Dataset URL (Common Human DNA Classification Dataset)
DATA_URL = "https://raw.githubusercontent.com/krishnaik06/DNA-Sequencing-Classifier/master/human_data.txt"
OUTPUT_DIR = "data/processed"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "training_data.csv")

def get_kmers(sequence, k=6):
    """
    Split a sequence into overlapped k-mers.
    Example: 'ATGCGT' -> 'ATGCGT' (if k=4: 'ATGC', 'TGCG', 'GCGT')
    """
    return [sequence[x:x+k].lower() for x in range(len(sequence) - k + 1)]

def download_data(url):
    print(f"Downloading dataset from {url}...")
    try:
        response = requests.get(url)
        response.raise_for_status()
        # The dataset is tab-separated: sequence \t class
        with open("raw_data.txt", "w") as f:
            f.write(response.text)
        print("Download complete.")
        return "raw_data.txt"
    except Exception as e:
        print(f"Error downloading data: {e}")
        return None

def preprocess_data(input_file):
    print("Preprocessing sequences into K-mers...")
    # Read the data
    df = pd.read_table(input_file)
    
    # Clean data (drop rows with NaN sequences)
    df = df.dropna(subset=['sequence'])
    print(f"Dropped rows with missing sequences. Remaining samples: {len(df)}")

    # Gene Family Labels Mapping
    class_map = {
        0: 'G protein coupled receptors',
        1: 'Tyrosine kinase',
        2: 'Tyrosine phosphatase',
        3: 'Ion channel',
        4: 'Transcription factor',
        5: 'RNA binding protein',
        6: 'Secretory protein'
    }
    
    # 1. Map classes to names
    df['class_name'] = df['class'].map(class_map)
    
    # 2. Convert raw sequences to k-mer words
    # We join kmers with space to make them look like "words" for vectorization
    df['words'] = df['sequence'].apply(lambda x: " ".join(get_kmers(x)))
    
    # 3. Vectorization (Bag of Words)
    # This prepares the numerical feature matrix
    print("Vectorizing k-mer words...")
    cv = CountVectorizer(ngram_range=(4,4)) # Using 4-mer words
    X = cv.fit_transform(df['words'])
    
    # For demonstration, we'll save a subset of the features + labels to CSV
    # because the full k-mer matrix is very sparse and large.
    # We'll save the processed dataframe with sequences and labels.
    
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    df[['sequence', 'class', 'class_name', 'words']].to_csv(OUTPUT_FILE, index=False)
    
    print(f"Success! Processed dataset saved to {OUTPUT_FILE}")
    print(f"Total samples: {len(df)}")
    print(f"Class distribution:\n{df['class_name'].value_counts()}")

if __name__ == "__main__":
    raw_file = download_data(DATA_URL)
    if raw_file:
        preprocess_data(raw_file)
        if os.path.exists(raw_file):
            os.remove(raw_file)
