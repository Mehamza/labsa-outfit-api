import os, json
from typing import Optional
from pathlib import Path

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")
SUPABASE_BUCKET = os.environ.get("SUPABASE_BUCKET", "wardrobe-images")

# Try to import supabase client if available
try:
    from supabase import create_client
    _SUPABASE_AVAILABLE = True
except Exception:
    _SUPABASE_AVAILABLE = False

class LocalStorage:
    def __init__(self, db_path="./data/wardrobe.json"):
        self.db_path = db_path
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        if not Path(self.db_path).exists():
            with open(self.db_path, "w") as f:
                json.dump({"items": {}}, f)

    def _load(self):
        with open(self.db_path, "r") as f:
            return json.load(f)

    def _save(self, data):
        with open(self.db_path, "w") as f:
            json.dump(data, f, indent=2)

    def save_item(self, item: dict):
        d = self._load()
        d["items"][item["item_id"]] = item
        self._save(d)

    def get_item(self, item_id: str):
        d = self._load()
        return d.get("items", {}).get(item_id)

    def list_items(self):
        d = self._load()
        return list(d.get("items", {}).values())

class SupabaseStorage:
    def __init__(self, url, key, bucket_name="wardrobe-images"):
        if not _SUPABASE_AVAILABLE:
            raise RuntimeError("supabase package not installed")
        self.client = create_client(url, key)
        self.bucket = bucket_name

    def save_item(self, item: dict):
        # store metadata in table 'wardrobe_items' and image in bucket (if local path provided)
        meta = item.copy()
        image_url = meta.pop("image_url", None)
        # upload image if it's a local path
        if image_url and (image_url.startswith("data/") or image_url.startswith("./") or image_url.startswith("/")):
            path = image_url
            file_name = Path(path).name
            with open(path, "rb") as f:
                self.client.storage.from_(self.bucket).upload(file_name, f)
            meta["image_url"] = self.client.storage.from_(self.bucket).get_public_url(file_name).get("publicURL")
        # upsert metadata
        self.client.table("wardrobe_items").upsert(meta).execute()

    def get_item(self, item_id: str):
        res = self.client.table("wardrobe_items").select("*").eq("item_id", item_id).execute()
        rows = res.data
        if not rows:
            return None
        return rows[0]

    def list_items(self):
        res = self.client.table("wardrobe_items").select("*").execute()
        return res.data

class StorageManager:
    def __init__(self):
        if SUPABASE_URL and SUPABASE_KEY and _SUPABASE_AVAILABLE:
            try:
                self.backend = SupabaseStorage(SUPABASE_URL, SUPABASE_KEY, SUPABASE_BUCKET)
                print("Using Supabase for storage")
            except Exception as e:
                print("Supabase init failed, falling back to local:", e)
                self.backend = LocalStorage()
        else:
            self.backend = LocalStorage()

    def save_item(self, item: dict):
        return self.backend.save_item(item)

    def get_item(self, item_id: str):
        return self.backend.get_item(item_id)

    def list_items(self):
        return self.backend.list_items()
