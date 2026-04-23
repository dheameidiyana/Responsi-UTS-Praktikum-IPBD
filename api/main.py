from fastapi import FastAPI
import json
import os

app = FastAPI()

# 🔥 ambil root project (bukan folder api)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FILE_PATH = os.path.join(BASE_DIR, "data", "raw", "articles.json")


@app.get("/")
def home():
    return {"message": "API aktif"}


@app.get("/articles")
def get_articles():
    print("📂 FILE PATH:", FILE_PATH)

    if not os.path.exists(FILE_PATH):
        return {"error": f"File tidak ditemukan: {FILE_PATH}"}

    with open(FILE_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    return data