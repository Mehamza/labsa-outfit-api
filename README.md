# Labsa Outfit Recommender (Phase 1)

This project is a Phase-1 structured FastAPI service that recommends outfits from a user's wardrobe using FashionCLIP/CLIP embeddings + a rule-based stylist engine. It is GPU-ready and supports Supabase for storage.

## Quick start (local, GPU recommended)

1. Copy `.env.example` to `.env` and fill SUPABASE variables if you want remote storage.
2. Create venv and install requirements:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

3. Run the server:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

4. Call the test client:

```bash
python test_client.py
```

## Deploying with GPU on Render/Railway
- Use the included `Dockerfile` which is based on a PyTorch CUDA runtime image.
- Set the environment variables in your host: `SUPABASE_URL`, `SUPABASE_KEY`, `SUPABASE_BUCKET`, `FASHIONCLIP_MODEL` (optional).

## Notes
- The embedding model name can be overridden with `FASHIONCLIP_MODEL`. If you want a domain-specific FashionCLIP model, set that env var (e.g. a Hugging Face model id).
- Supabase usage requires the `supabase` Python package and a running Supabase project with a `wardrobe_items` table. I can provide SQL migration for that on request.
