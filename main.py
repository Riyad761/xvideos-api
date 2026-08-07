from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from xvideos_api import Client

app = FastAPI(title="XVideos API", version="1.0.0")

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
    return {
        "status": "API is running!",
        "message": "XVideos API"
    }


@app.get("/video", response_model=VideoInfo)
async def get_video(url: str):
    try:
        video = await client.get_video(url=url)

        try:
            await video.load(html=True)
        except Exception:
            pass

        author = "Unknown"
        try:
            if getattr(video, "author", None):
                author = getattr(video.author, "name", "Unknown")
        except Exception:
            pass

        return VideoInfo(
            title=str(getattr(video, "title", "")),
            author=author,
            views=str(getattr(video, "views", "")),
            length=str(getattr(video, "length", "")),
            description=str(getattr(video, "description", "")),
            publish_date=str(getattr(video, "publish_date", "")),
            thumbnail_url=str(getattr(video, "thumbnail_url", ""))
        )

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/search")
async def search(query: str, pages: int = 1):
    try:
        results = []

        async for item in client.search(query=query, pages=pages):
            try:
                results.append({
                    "success": item.is_success,
                    "url": str(item.url),
                    "error": str(item.error) if item.error else None,
                    "video_type": str(type(item.video))
                })
            except Exception as err:
                results.append({
                    "debug_error": str(err)
                })

        return {
            "query": query,
            "results": results
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
