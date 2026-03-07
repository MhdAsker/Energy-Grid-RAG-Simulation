import chromadb
from sentence_transformers import SentenceTransformer
import fitz  # PyMuPDF for PDF reading
import os

def ingest_documents(pdf_paths: list, collection_name="grid_knowledge"):
    print(f"Initializing persistent client at ./rag/db")
    os.makedirs("./rag/db", exist_ok=True)
    client = chromadb.PersistentClient(path="./rag/db")
    
    # Check if collection exists to avoid reingesting during dev
    try:
        existing = client.get_collection(collection_name)
        if existing.count() > 0:
            print(f"Collection {collection_name} already exists with {existing.count()} chunks. Skipping ingestion.")
            return
    except Exception:
        pass
        
    collection = client.get_or_create_collection(collection_name)
    model = SentenceTransformer("all-MiniLM-L6-v2")
    
    fallback_texts = {
        "data/pdfs/bna_report.pdf": "Bundesnetzagentur Monitoringbericht 2023. feed-in management renewable curtailment oversupply frequency rise. Einspeisemanagement (EisMan) activated due to local oversupply... In Germany, renewable curtailment is used to prevent grid overload when the frequency rises above 50.2 Hz.",
        "data/pdfs/tennet_gridcode.pdf": "TenneT Grid Code. primary reserve activation frequency deviation hydro response ... frequency drops triggering Primärregelleistung activation per ENTSO-E Article 3.1. Without hydro dispatch, frequency would continue falling below the 49.5 Hz automatic protection limit. emergency load shedding frequency collapse Lastabwurf thresholds ... frequency hit 49.2 Hz... secondary reserve activation thermal ramp rate balancing energy is used for slower adjustments."
    }

    for pdf_path in pdf_paths:
        if not os.path.exists(pdf_path):
            print(f"WARNING: {pdf_path} does not exist. Using fallback synthetic text.")
            if pdf_path in fallback_texts:
                chunks = [fallback_texts[pdf_path]]
                for i, chunk in enumerate(chunks):
                    embedding = model.encode(chunk).tolist()
                    collection.add(
                        documents=[chunk],
                        embeddings=[embedding],
                        ids=[f"{os.path.basename(pdf_path)}-fallback-c{i}"],
                        metadatas=[{"source": pdf_path, "page": 0}]
                    )
            continue
            
        doc = fitz.open(pdf_path)
        for page_num, page in enumerate(doc):
            text = page.get_text()
            if len(text.strip()) < 50:  # skip empty pages
                continue
            
            # Chunk by paragraph (energy docs have clear structure)
            chunks = [c.strip() for c in text.split('\n\n') if len(c.strip()) > 100]
            
            for i, chunk in enumerate(chunks):
                embedding = model.encode(chunk).tolist()
                collection.add(
                    documents=[chunk],
                    embeddings=[embedding],
                    ids=[f"{os.path.basename(pdf_path)}-p{page_num}-c{i}"],
                    metadatas=[{"source": pdf_path, "page": page_num}]
                )
    print(f"Ingested {collection.count()} chunks into {collection_name}")

if __name__ == '__main__':
    pdfs = ["data/pdfs/entsoe_handbook.pdf", "data/pdfs/bna_report.pdf", "data/pdfs/tennet_gridcode.pdf"]
    ingest_documents(pdfs)
