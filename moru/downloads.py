from __future__ import annotations

from dataclasses import dataclass
from os import scandir
from pathlib import Path


PARTIAL_SUFFIXES = (".crdownload", ".part", ".partial", ".download", ".opdownload", ".filepart", ".tmp")


@dataclass
class DownloadSnapshot:
    files: dict[str, tuple[int, int]]
    partial: set[str]


def read_downloads(folder):
    files = {}
    partial = set()
    try:
        with scandir(folder) as entries:
            for entry in entries:
                name = entry.name
                folded = name.casefold()
                if name.startswith((".", "~", "$")) or folded in {"desktop.ini", "thumbs.db"}:
                    continue
                try:
                    if not entry.is_file(follow_symlinks=False):
                        continue
                    suffix = next((item for item in PARTIAL_SUFFIXES if folded.endswith(item)), None)
                    if suffix:
                        partial.add(folded[:-len(suffix)])
                        continue
                    status = entry.stat(follow_symlinks=False)
                except OSError:
                    continue
                files[name] = (status.st_size, status.st_mtime_ns)
    except OSError:
        return None
    return DownloadSnapshot(files, partial)


class DownloadTracker:
    def __init__(self, folder):
        self.folder = Path(folder)
        self.known = None
        self.pending = {}

    def update(self, snapshot, now):
        eligible = {name: info for name, info in snapshot.files.items() if name.casefold() not in snapshot.partial}
        if self.known is None:
            self.known = set(eligible)
            return []
        self.known.intersection_update(snapshot.files)
        self.pending = {name: value for name, value in self.pending.items() if name in eligible}
        complete = []
        for name, info in eligible.items():
            if name in self.known:
                continue
            previous, since = self.pending.get(name, (None, now))
            if info != previous:
                self.pending[name] = (info, now)
            elif now - since >= (5 if info[0] == 0 else 1.8):
                self.known.add(name)
                del self.pending[name]
                complete.append(self.folder / name)
        return complete
