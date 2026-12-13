import os
from pathlib import Path
from huggingface_hub import upload_folder

if __name__ == "__main__":
    upload_folder(
        folder_path=str(
            Path(__file__).resolve().parents[1] /
            "app"),
        repo_id=os.environ["HF_SPACE_ID"],
        token=os.environ["HF_TOKEN"],
        repo_type="space",
        allow_patterns=[
            "*.py",
            "*.csv",
            "*.png",
            "models/*.joblib",
            "models/metrics.json",
            "Dockerfile",
            "requirements.txt",
            "README.md"],
        ignore_patterns=[
            ".*",
            "**/.*",
            "**/__pycache__/**"])
