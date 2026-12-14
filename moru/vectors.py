"""Optional on-device multilingual E5 and persistent Chroma."""
import hashlib
import json
import os
from pathlib import Path

from .library import check

MODEL_ID = "intfloat/multilingual-e5-small"


class Vectors:
    def __init__(self, model_path, database):
        os.environ["HF_HUB_OFFLINE"] = "1"
        os.environ["TRANSFORMERS_OFFLINE"] = "1"
        os.environ["ANONYMIZED_TELEMETRY"] = "False"
        from chromadb import EphemeralClient, PersistentClient
        from chromadb.config import Settings
        from sentence_transformers import SentenceTransformer

        model_path = Path(model_path).resolve(strict=True)
        manifest = hashlib.sha256(str(model_path).encode())
        for path in sorted(model_path.rglob("*")):
            if path.is_file():
                info = path.stat()
                manifest.update(f"{path.relative_to(model_path)}:{info.st_size}:{info.st_mtime_ns}".encode())
        self.model = SentenceTransformer(str(model_path), local_files_only=True, trust_remote_code=False)
        settings = Settings(anonymized_telemetry=False)
        client = PersistentClient(path=str(database), settings=settings) if database else EphemeralClient(settings=settings)
        self.collection = client.get_or_create_collection(
            "moru-" + manifest.hexdigest()[:20], embedding_function=None, metadata={"hnsw:space": "cosine"}
        )

    def sync(self, docs, cancel):
        entries = {}
        for doc in docs.values():
            for index, passage in enumerate(doc.passages):
                key = hashlib.sha256(json.dumps((str(doc.path), doc.modified, doc.size, index, passage.text),
                                                 ensure_ascii=False).encode()).hexdigest()
                entries[key] = (doc, index, passage)
        existing = set(self.collection.get(include=[])["ids"])
        inserted = []
        missing = sorted(entries.keys() - existing)
        try:
            for start in range(0, len(missing), 48):
                check(cancel)
                batch = missing[start:start + 48]
                rows = [entries[key] for key in batch]
                embeddings = self.model.encode(["passage: " + doc.path.stem + " " + p.text for doc, _, p in rows],
                                               normalize_embeddings=True, show_progress_bar=False).tolist()
                check(cancel)
                self.collection.upsert(ids=batch, embeddings=embeddings, metadatas=[
                    {"path": str(doc.path), "document_id": hashlib.sha256(str(doc.path).encode()).hexdigest(),
                     "modified": doc.modified, "index": index, "position": p.position}
                    for doc, index, p in rows
                ])
                inserted.extend(batch)
            check(cancel)
        except Exception:
            for start in range(0, len(inserted), 1000):
                self.collection.delete(ids=inserted[start:start + 1000])
            raise
        removed = sorted(existing - entries.keys())
        for start in range(0, len(removed), 1000):
            self.collection.delete(ids=removed[start:start + 1000])

    def query(self, text):
        count = self.collection.count()
        if not count or not text.strip():
            return {}
        vector = self.model.encode(["query: " + text], normalize_embeddings=True, show_progress_bar=False).tolist()
        result = self.collection.query(query_embeddings=vector, n_results=min(120, count),
                                       include=["metadatas", "distances"])
        hits = {}
        for row, distance in zip(result["metadatas"][0], result["distances"][0]):
            hits.setdefault(row["path"], (1.0 - distance, row["index"]))
        return hits

