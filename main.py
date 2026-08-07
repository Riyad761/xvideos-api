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
            if not item.is_success or item.video is None:
                continue

            try:
                v = item.video

                # সব তথ্য লোড করার চেষ্টা
                try:
                    await v.load(html=True, anything_else=True)
                except Exception:
                    try:
                        await v.load(html=True)
                    except Exception:
                        pass

                author = "Unknown"
                try:
                    if getattr(v, "author", None):
                        author = getattr(v.author, "name", "Unknown")
                except Exception:
                    pass

                results.append({
                    "title": str(getattr(v, "title", "")),
                    "author": author,
                    "url": str(item.url),
                    "duration": str(getattr(v, "length", "")),
                    "views": str(getattr(v, "views", "")),
                    "thumbnail": str(getattr(v, "thumbnail_url", ""))
                })

            except Exception:
                continue

        return {
            "query": query,
            "results": results
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/download")
async def download(url: str):
    try:
        video = await client.get_video(url=url)

        try:
            await video.load(html=True, anything_else=True)
        except Exception:
            try:
                await video.load(html=True)
            except Exception:
                pass

                print("========== VIDEO ATTRIBUTES ==========")
        print(dir(video))

        mp4 = None

        fields = [
            "download_url",
            "download",
            "content_url",
            "video_url",
            "high_quality",
            "low_quality"
        ]

        for field in fields:
            value = getattr(video, field, None)
            if value:
                mp4 = str(value)
                break

        if not mp4:
            files = getattr(video, "files", None)
            if isinstance(files, dict):
                mp4 = files.get("high") or files.get("low")

        if not mp4:
            raise HTTPException(
                status_code=404,
                detail="MP4 download URL not found"
            )

        return {
            "title": str(getattr(video, "title", "")),
            "download": mp4
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
