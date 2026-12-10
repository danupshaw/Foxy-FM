import importlib.util
from pathlib import Path
import unittest

spec=importlib.util.spec_from_file_location("model",Path(__file__).parents[1]/"custom_components/foxy_fm/model.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class ModelTests(unittest.TestCase):
    def test_url_preserves_query(self):
        u="https://music.apple.com/us/album/example/123?i=456"
        self.assertEqual(m.apple_url(u),u)
    def test_url_rejects_ssrf(self):
        for u in ["http://music.apple.com/us/album/a/1","https://music.apple.com.evil.test/us/album/a/1","https://music.apple.com@127.0.0.1/us/album/a/1","https://music.apple.com:443/us/album/a/1","https://127.0.0.1/us/album/a/1","https://music.apple.com/us/album/a/1\n"]:
            with self.subTest(u=u),self.assertRaises(ValueError):m.apple_url(u)
    def test_song(self):
        f=m.parse_apple("<title>Banana &amp; Pancakes - Song by Jack Johnson - Apple Music</title>","https://music.apple.com/us/album/a/1?i=2")
        self.assertEqual((f["song"],f["artist"]),("Banana & Pancakes","Jack Johnson"))
    def test_album(self):
        f=m.parse_apple("<title>Parachutes - Album by Coldplay - Apple Music</title>","https://music.apple.com/us/album/a/1")
        self.assertEqual(f["album"],"Parachutes")
    def test_playlist(self):
        self.assertEqual(m.parse_apple("<title>Pure Piano - Playlist - Apple Music</title>","https://music.apple.com/us/playlist/a/pl.1")["playlist"],"Pure Piano")
    def test_artist(self):
        self.assertEqual(m.parse_apple("<title>Coldplay - Apple Music</title>","https://music.apple.com/us/artist/a/1")["artist"],"Coldplay")
    def test_unrecognized(self):
        with self.assertRaises(ValueError):m.parse_apple("<title>Error</title>","https://music.apple.com/us/album/a/1")
    def test_command(self):
        self.assertEqual(m.play_command({"song":"Song","artist":"Artist"},"Apple Music","Kitchen"),"Play the song Song by Artist on the Kitchen from Apple Music")
        self.assertEqual(
            m.play_command({"song": "Talk on Indolence", "artist": "The Avett Brothers"}, "Apple Music"),
            "Play the song Talk on Indolence by The Avett Brothers on Apple Music",
        )
        self.assertEqual(
            m.play_command({"artist": "Example Artist"}, "My Apple Music", "Downstairs"),
            "Play music from Example Artist on the Downstairs from My Apple Music",
        )
        self.assertEqual(
            m.play_command({"song": "Song", "artist": "Artist"}, "Apple Music", "Kitchen", group_wording="provider_first"),
            "Play the song Song by Artist from Apple Music on the Kitchen group",
        )
        self.assertEqual(m.play_command({"command":"test"},"Apple Music"),"test")
        with self.assertRaises(ValueError):m.play_command({"song":"Song"},"Apple Music")
    def test_dedupe(self):
        h=[];r={"media_title":"Long song title A","artist":"A","source_id":"group","timestamp":"2026-01-01T00:00:00+00:00"}
        self.assertTrue(m.add_history(h,r))
        self.assertFalse(m.add_history(h,{**r,"timestamp":"2026-01-01T00:00:04+00:00"}))
        self.assertTrue(m.add_history(h,{**r,"source_id":"another"}))
        self.assertTrue(m.add_history(h,{**r,"media_title":"Long song title B"}))
        self.assertTrue(m.add_history(h,{**r,"timestamp":"2026-01-01T00:00:06+00:00"}))
    def test_import(self):
        rows=m.import_history([{"media_title":"a","artist":"b","timestamp":"2025-01-01T00:00:00","echo_used":"Echo","entity_picture":"javascript:alert(1)"},{"media_title":"bad","timestamp":"bad"}])
        self.assertEqual(len(rows),1);self.assertEqual(rows[0]["entity_picture"],"")
    def test_history_bound(self):
        h=[]
        for i in range(520):
            m.add_history(h,{"media_title":str(i),"artist":"A","source_id":"x","timestamp":"2026-01-01T00:00:00+00:00"})
        self.assertEqual(len(h),500)

if __name__=="__main__":unittest.main()
