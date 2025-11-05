import requests
BASE = "http://localhost:8000"

sample = {
    "user_profile": {
        "user_id": "u1",
        "gender": "female",
        "body_shape": "hourglass",
        "style_pref": ["chic"],
        "occasion": "casual"
    },
    "wardrobe_items": [
        {"item_id": "top1", "image_url": "data/sample_wardrobe/top1.jpg", "category": "top", "tags": ["casual"]},
        {"item_id": "bottom1", "image_url": "data/sample_wardrobe/bottom1.jpg", "category": "bottom", "tags": ["casual"]},
        {"item_id": "shoes1", "image_url": "data/sample_wardrobe/shoes1.jpg", "category": "shoes", "tags": ["casual"]}
    ],
    "top_k": 3
}

if __name__ == '__main__':
    resp = requests.post(BASE + "/recommend", json=sample)
    print(resp.status_code)
    print(resp.json())
