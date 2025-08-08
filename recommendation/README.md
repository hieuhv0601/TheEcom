📚 Recommendation Service
This service provides product recommendations based on:

🛍️ Search query (semantic matching)

🛒 Similar products (based on content and metadata)

Built with:

🔥 FastAPI

🤖 SentenceTransformers

🧠 Scikit-learn

📦 API Endpoints

1. Recommend by Text (Search)
   POST /recommend/text

Purpose: Recommend products based on a text search query (semantic).

Request Body:

json
Copy
Edit
{
"query": "leather bag",
"top_k": 5
}
Response:

json
Copy
Edit
[
{
"id": "1",
"title": "Brown Leather Bag",
"score": 0.9123
},
{
"id": "3",
"title": "Black Shoulder Leather Bag",
"score": 0.8891
}
] 2. Recommend Similar Products
GET /recommend/similar/{product_id}

Purpose: Find similar products to a given product ID.

Path Parameter:

product_id: ID of the product to find similar items.

Response:

json
Copy
Edit
{
"id": "1",
"recommendIds": ["2", "5", "8", "12", "14"]
} 3. Recompute Product Embeddings
POST /refresh

Purpose: Reload products from the data source and recompute embeddings.

Usage: Call this API whenever you add/update/delete products from json-server.

No Request Body

Response:

json
Copy
Edit
{
"message": "Product data and embeddings recomputed."
}
⚙️ How It Works

Component Description
/products (json-server) Product data source
/recommend/text Search via semantic embedding similarity
/recommend/similar/{id} Find products close in meaning and attributes
/refresh Reload products dynamically without restarting server
🛠️ Project Structure
recommendation_service/
├── app/
│ ├── main.py # FastAPI app definition
│ ├── schema.py # Request/response Pydantic models
│ ├── model.py # SentenceTransformer model + embedding helper
│ ├── recommender.py # Business logic for recommendation
│ ├── utils.py # Utilities: load products
├── data/
│ └── products.json # (Optional backup data)
├── run.py # Entry point
├── requirements.txt # Python dependencies
├── README.md # 📚 (this file)

🚀 Run the App
Start your JSON Server (at port 9999):
json-server --watch db.json --port 9999

Run the FastAPI app:
uvicorn run:app --reload --port 8000

Test APIs via Swagger UI:
http://localhost:8000/docs

🎯 Notes:
Embedding caching helps avoid recomputing every request.

Automatically skip products that are unavailable or out of stock when recommending.

Everything runs lightweight, ready for Docker deploy if needed.
