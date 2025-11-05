import io, os, requests
from PIL import Image
import numpy as np
import torch

# We'll try to load a FashionCLIP-style model if available; otherwise fall back to standard CLIP.
# The model name can be overridden with the FASHIONCLIP_MODEL env var.
from transformers import CLIPProcessor, CLIPModel

class EmbeddingService:
    def __init__(self, model_name: str = "openai/clip-vit-base-patch32"):
        self.model_name = model_name
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        try:
            self.model = CLIPModel.from_pretrained(model_name).to(self.device)
            self.processor = CLIPProcessor.from_pretrained(model_name)
            print(f"Loaded CLIP model: {model_name}") 
        except Exception as e:
            print("Failed to load model:", e)
            raise

    def embed_image(self, pil_img: Image.Image):
        inputs = self.processor(images=pil_img, return_tensors="pt").to(self.device)
        with torch.no_grad():
            image_embeds = self.model.get_image_features(**inputs)
        vec = image_embeds.cpu().numpy()[0]
        vec = vec / (np.linalg.norm(vec) + 1e-10)
        return vec

    def embed_image_from_url(self, url: str):
        # Accept local file paths too (for sample images)
        if url.startswith("data/") or url.startswith("./") or url.startswith("/"):
            img = Image.open(url).convert("RGB")
            return self.embed_image(img)
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        img = Image.open(io.BytesIO(resp.content)).convert("RGB")
        return self.embed_image(img)

    def embed_text(self, text: str):
        inputs = self.processor(text=[text], return_tensors="pt").to(self.device)
        with torch.no_grad():
            text_embeds = self.model.get_text_features(**inputs)
        vec = text_embeds.cpu().numpy()[0]
        vec = vec / (np.linalg.norm(vec) + 1e-10)
        return vec
