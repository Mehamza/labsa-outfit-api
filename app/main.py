from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from app.embeddings import EmbeddingService
from app.scorer import recommend_outfits
from app.storage import StorageManager
import os

app = FastAPI(title="Labsa Outfit Recommender (Phase 1)")

# Initialize services
MODEL_NAME = os.environ.get("FASHIONCLIP_MODEL", "openai/clip-vit-base-patch32")
embed_svc = EmbeddingService(model_name=MODEL_NAME)
storage = StorageManager()

# -------------------------------
# Data Models
# -------------------------------

class WardrobeItemIn(BaseModel):
    user_id: str                     # ✅ NEW: user ID
    item_id: str
    image_url: Optional[str] = None
    category: str
    subtype: Optional[str] = None
    color: Optional[List[str]] = None
    tags: Optional[List[str]] = None
    patterns: Optional[List[str]] = None
    size: Optional[str] = None

class UserProfile(BaseModel):
    user_id: Optional[str] = None
    gender: Optional[str] = None
    age: Optional[int] = None
    body_shape: Optional[str] = None
    skin_tone: Optional[str] = None
    style_pref: Optional[List[str]] = None
    occasion: Optional[str] = None
    temperature_c: Optional[float] = None

class RecommendRequest(BaseModel):
    user_profile: UserProfile
    wardrobe_ids: Optional[List[str]] = None
    wardrobe_items: Optional[List[WardrobeItemIn]] = None
    top_k: int = 5

# -------------------------------
# API Endpoints
# -------------------------------

@app.post("/wardrobe/upload")
async def upload_item(item: WardrobeItemIn):
    """
    Upload a wardrobe item linked to a specific user.
    """
    emb = None
    if item.image_url:
        try:
            emb = embed_svc.embed_image_from_url(item.image_url)
        except Exception as e:
            print("Embedding error:", e)
            emb = None

    storage.save_item({
        "user_id": item.user_id,  # ✅ include user_id in saved data
        "item_id": item.item_id,
        "image_url": item.image_url,
        "category": item.category,
        "subtype": item.subtype,
        "color": item.color or [],
        "tags": item.tags or [],
        "patterns": item.patterns or [],
        "size": item.size,
        "embedding": emb.tolist() if emb is not None else None,
    })

    return {
        "status": "ok",
        "user_id": item.user_id,
        "item_id": item.item_id
    }

@app.post("/recommend")
async def recommend(req: RecommendRequest):
    # Load or ingest wardrobe
    items = []
    if req.wardrobe_items:
        for it in req.wardrobe_items:
            emb = None
            if it.image_url:
                try:
                    emb = embed_svc.embed_image_from_url(it.image_url)
                except Exception as e:
                    print("embed error:", e)
            items.append({
                "item_id": it.item_id,
                "image_url": it.image_url,
                "category": it.category,
                "subtype": it.subtype,
                "color": it.color or [],
                "tags": it.tags or [],
                "patterns": it.patterns or [],
                "size": it.size,
                "embedding": emb.tolist() if emb is not None else None,
            })
    elif req.wardrobe_ids:
        for i in req.wardrobe_ids:
            item = storage.get_item(i)
            if item:
                # ensure embedding exists
                if item.get("embedding") is None and item.get("image_url"):
                    try:
                        emb = embed_svc.embed_image_from_url(item.get("image_url"))
                        item["embedding"] = emb.tolist()
                        storage.save_item(item)
                    except Exception as e:
                        print("Embedding failed for", item.get("item_id"), e)
                items.append(item)
    else:
        raise HTTPException(status_code=400, detail="No wardrobe provided")

    recs = recommend_outfits(req.user_profile.dict(), items, top_k=req.top_k)
    return {"recommendations": recs}

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/recommend_outfit")
async def recommend_outfit(req: RecommendRequest):
    return await recommend(req)
