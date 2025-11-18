"""
Pre-download HuggingFace models to avoid runtime downloads and rate limits.
This script is run during Docker build to cache models in the image.
"""
from sentence_transformers import SentenceTransformer
import os

# Set cache directory
cache_dir = os.path.expanduser("~/.cache/huggingface")
os.makedirs(cache_dir, exist_ok=True)

print("📥 Downloading models for embedding...")

# Download the embedding model used in answer_retriever.py
MODEL_NAME = 'BAAI/bge-large-en-v1.5'
print(f"Downloading {MODEL_NAME}...")
model = SentenceTransformer(MODEL_NAME)
print(f"✅ {MODEL_NAME} downloaded successfully!")

print("🎉 All models downloaded and cached!")
