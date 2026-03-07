import chromadb
from sentence_transformers import SentenceTransformer

def retrieve(query: str, n_results=3, collection_name="grid_knowledge"):
    client = chromadb.PersistentClient(path="./rag/db")
    collection = client.get_collection(collection_name)
    model = SentenceTransformer("all-MiniLM-L6-v2")
    
    query_embedding = model.encode(query).tolist()
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=n_results
    )
    
    if not results["documents"] or not results["documents"][0]:
        return []
    
    # Return clean list of relevant chunks
    return results["documents"][0]  # top chunks
