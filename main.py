from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import asyncio
from xvideos_api import Client
from xvideos_api import sorting

app = FastAPI(title="XVideos API", version="1.0.0")

# CORS enable করা হচ্ছে যাতে যেকোনো ওয়েবসাইট থেকে ব্যবহার করা যায়
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

client = Client()

class VideoInfo(BaseModel):
    title: str
    author: str
    views: str
    length: str
    description: str
    publish_date: str
    thumbnail_url: str

@app.get("/")
def home():
    return {"status": "API is running!", "message": "XVideos API by EchterAlsFake"}

@app.get("/video", response_model=VideoInfo)
async def get_video(url: str):
    try:
        video = await client.get_video(url=url)
        await video.load(html=True)
        author_name = video.author.name if video.author else "Unknown"
        return VideoInfo(
            title=video.title,
            author=author_name,
            views=video.views,
            length=video.length,
            description=video.description,
            publish_date=video.publish_date,
            thumbnail_url=video.thumbnail_url
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/search")
async def search(query: str, pages: int = 1):
    try:
        search_gen = client.search(query=query, pages=pages)
        results = []

        async for item in search_gen:
            if not item.is_success or item.video is None:
                continue

            v = item.video

            print("VIDEO:", v)
            print("FIELDS:", dir(v))

            results.append({
                "url": item.url
            })

        return {
            "query": query,
            "results": results
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
