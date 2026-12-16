# -*- coding: utf-8 -*-
"""Pause persistante après redémarrage + sélection de fichiers (sans réseau)."""
import os, sys, tempfile, time, unittest
from pathlib import Path

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import libtorrent as lt
import torrent_manager as tmod


def make_torrent(src_dir: Path) -> bytes:
    (src_dir / "pack").mkdir()
    for n in ("a.txt", "b.txt", "c.txt"):
        (src_dir / "pack" / n).write_bytes(os.urandom(40000))
    fs = lt.file_storage()
    lt.add_files(fs, str(src_dir / "pack"))
    ct = lt.create_torrent(fs)
    lt.set_piece_hashes(ct, str(src_dir))
    return lt.bencode(ct.generate())


class TestPauseSelection(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        tmod.DATA_DIR = self.tmp / "data"
        tmod.TORRENTS_STORAGE = tmod.DATA_DIR / "torrents"
        tmod.STATE_FILE = tmod.DATA_DIR / "state.json"
        self.tbytes = make_torrent(self.tmp)
        self.dl = str(self.tmp / "dl")

    def new_manager(self):
        m = tmod.TorrentManager()
        m.running = False  # pas de threads de surveillance utiles ici
        return m

    def test_select_then_pause_survives_restart(self):
        m = self.new_manager()
        meta = m.add_torrent_file(self.tbytes, "t.torrent", save_path=self.dl, select_files=True)
        h = meta["hash"]
        files = m.get_files(h)
        self.assertTrue(files["metadata"])
        self.assertEqual(len(files["files"]), 3)
        self.assertTrue(all(f["priority"] == 0 for f in files["files"]))
        self.assertTrue(m.set_files(h, [files["files"][1]["index"]]))
        time.sleep(0.3)
        self.assertEqual(list(m.handles[h].get_file_priorities()).count(4), 1)

        self.assertTrue(m.pause_torrent(h))
        flags = m.handles[h].flags()
        self.assertTrue(flags & lt.torrent_flags.paused)
        self.assertFalse(flags & lt.torrent_flags.auto_managed)
        m.session = None

        m2 = self.new_manager()
        flags2 = m2.handles[h].flags()
        self.assertTrue(flags2 & lt.torrent_flags.paused, "le torrent doit rester en pause au redémarrage")
        self.assertFalse(flags2 & lt.torrent_flags.auto_managed)
        self.assertEqual(list(m2.handles[h].get_file_priorities()).count(4), 1)


if __name__ == "__main__":
    unittest.main()
