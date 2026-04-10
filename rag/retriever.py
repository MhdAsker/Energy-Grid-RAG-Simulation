import chromadb
from sentence_transformers import SentenceTransformer

# Global model instance to avoid reloading
_model = None
_client = None
_collection = None

def _get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model

def _get_collection(collection_name="grid_knowledge"):
    global _client, _collection
    if _client is None:
        _client = chromadb.PersistentClient(path="./rag/db")
    if _collection is None:
        _collection = _client.get_collection(collection_name)
    return _collection

def retrieve(query: str, n_results=3, collection_name="grid_knowledge"):
    collection = _get_collection(collection_name)
    model = _get_model()

    query_embedding = model.encode(query).tolist()
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results
    )

    if not results["documents"] or not results["documents"][0]:
        return []

    # Return clean list of relevant chunks
    return results["documents"][0]  # top chunks
