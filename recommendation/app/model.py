from sentence_transformers import SentenceTransformer
import torch

embedding_model = SentenceTransformer(
    "nomic-ai/nomic-embed-text-v1",
    trust_remote_code=True   # ✅ thêm dòng này để cho phép load config đặc biệt
)

def embed_text(texts):
    embeddings = embedding_model.encode(
        texts,
        convert_to_tensor=True,
        normalize_embeddings=True
    )
    return embeddings
