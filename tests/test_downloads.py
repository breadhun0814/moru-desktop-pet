from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from moru.downloads import DownloadSnapshot, DownloadTracker, read_downloads


class DownloadTests(unittest.TestCase):
    def test_baseline_and_stability(self):
        folder = Path("Downloads")
        tracker = DownloadTracker(folder)
        existing = {"existing.pdf": (10, 100)}
        self.assertEqual(tracker.update(DownloadSnapshot(existing, set()), 0), [])
        added = {**existing, "new.pdf": (50, 110)}
        self.assertEqual(tracker.update(DownloadSnapshot(added, set()), 1), [])
        added["new.pdf"] = (60, 120)
        self.assertEqual(tracker.update(DownloadSnapshot(added, set()), 2.5), [])
        self.assertEqual(tracker.update(DownloadSnapshot(added, set()), 4), [])
        self.assertEqual(tracker.update(DownloadSnapshot(added, set()), 4.5), [folder / "new.pdf"])
        self.assertEqual(tracker.update(DownloadSnapshot(added, set()), 8), [])

    def test_partial_and_placeholder(self):
        with TemporaryDirectory() as directory:
            folder = Path(directory)
            (folder / "report.pdf.part").write_bytes(b"transfer")
            (folder / "report.pdf").touch()
            tracker = DownloadTracker(folder)
            snapshot = read_downloads(folder)
            self.assertEqual(snapshot.partial, {"report.pdf"})
            self.assertEqual(tracker.update(snapshot, 0), [])
            self.assertEqual(tracker.update(snapshot, 8), [])
            (folder / "report.pdf.part").replace(folder / "report.pdf")
            snapshot = read_downloads(folder)
            self.assertEqual(tracker.update(snapshot, 9), [])
            self.assertEqual(tracker.update(snapshot, 11), [folder / "report.pdf"])
