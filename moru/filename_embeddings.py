"""Optional CPU-only filename similarity for desktop search."""

from collections import OrderedDict
from heapq import nsmallest
from pathlib import Path
import re
from threading import Lock

from .library import Cancelled, Candidate, check, filename_order, filename_query, normalize


TITLE_LIMIT = 512
MIN_SIMILARITY = .85
SIMILARITY_WINDOW = .03


def model_pack(project):
    for path in (project / "moru/assets/search/filename-e5", project / ".models/filename-e5"):
        if (path / "model.onnx").is_file() and (path / "tokenizer.json").is_file():
            return path
    return None


def filename_text(stem):
    return " ".join(re.sub(r"[^\w\s]|_", " ", normalize(stem)).split())


class FilenameEmbeddings:
    def __init__(self, pack: Path):
        self.pack = pack
        self.cache = OrderedDict()
        self.lock = Lock()
        self.session = None
        self.failed = False

    def encode(self, texts):
        import numpy as np

        if self.session is None:
            import onnxruntime as ort
            from tokenizers import Tokenizer

            tokenizer = Tokenizer.from_file(str(self.pack / "tokenizer.json"))
            tokenizer.enable_truncation(max_length=64)
            tokenizer.enable_padding(pad_id=tokenizer.token_to_id("<pad>"), pad_token="<pad>")
            options = ort.SessionOptions()
            options.intra_op_num_threads = 2
            self.session = ort.InferenceSession(str(self.pack / "model.onnx"), options, providers=["CPUExecutionProvider"])
            self.tokenizer = tokenizer
        batch = self.tokenizer.encode_batch(texts)
        mask = np.asarray([item.attention_mask for item in batch], dtype=np.int64)
        arrays = {
            "input_ids": np.asarray([item.ids for item in batch], dtype=np.int64),
            "attention_mask": mask,
            "token_type_ids": np.asarray([item.type_ids for item in batch], dtype=np.int64),
        }
        tokens, *_ = self.session.run(None, {item.name: arrays[item.name] for item in self.session.get_inputs()})
        pooled = (tokens * mask[:, :, None]).sum(axis=1, dtype=np.float32) / mask.sum(axis=1, keepdims=True)
        return (pooled / np.maximum(np.linalg.norm(pooled, axis=1, keepdims=True), 1e-12)).astype(np.float32)

    def search(self, docs, query, excluded, limit, cancel):
        query, extension = filename_query(query)
        query = filename_text(query)
        if len(query) < 2 or not any(char.isalpha() for char in query):
            return []
        numbers = set(re.findall(r"\d+", query))
        candidates = nsmallest(TITLE_LIMIT, (
            doc for doc in docs if doc.path not in excluded
            and (not extension or normalize(doc.path.suffix) == extension)
            and numbers.issubset(re.findall(r"\d+", normalize(doc.path.stem)))
        ), key=lambda doc: (-doc.modified, str(doc.path)))
        titles = [(doc, title) for doc in candidates if (title := filename_text(doc.path.stem))]
        if not titles:
            return []

        with self.lock:
            check(cancel)
            if self.failed:
                return []
            try:
                vector = self.encode(["query: " + query])[0]
                keys = dict.fromkeys(title for _, title in titles)
                missing = [title for title in keys if title not in self.cache]
                for title in keys.keys() & self.cache.keys():
                    self.cache.move_to_end(title)
                for start in range(0, len(missing), 24):
                    check(cancel)
                    batch = missing[start:start + 24]
                    vectors = self.encode(["query: " + title for title in batch])
                    self.cache.update(zip(batch, vectors))
                    while len(self.cache) > TITLE_LIMIT * 2:
                        self.cache.popitem(last=False)
                ranked = []
                for doc, title in titles:
                    check(cancel)
                    score = float(vector @ self.cache[title])
                    if score >= MIN_SIMILARITY and doc.path.is_file():
                        ranked.append(Candidate(doc, None, score, semantic=True))
                results = nsmallest(limit, ranked, key=filename_order)
                return [item for item in results if item.score >= results[0].score - SIMILARITY_WINDOW]
            except Cancelled:
                raise
            except Exception:
                self.failed = True
                self.session = None
                self.cache.clear()
                return []
