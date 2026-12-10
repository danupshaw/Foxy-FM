import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest
spec=importlib.util.spec_from_file_location("model",Path(__file__).parents[1]/"custom_components/foxy_fm/model.py")
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
class DiscoveryTests(unittest.TestCase):
    def test_model_not_name(self):
        self.assertEqual(m.player_kind("alexa_media","Speaker Group","A3C9PE6TNYLTCH"),"group")
        self.assertEqual(m.player_kind("alexa_media","Echo Spot","unknown"),"echo")
        self.assertEqual(m.player_kind("alexa_media","WiiM Pro","unknown"),"echo")
        self.assertEqual(m.player_kind("cast","Echo Spot",""),"other")
        self.assertEqual(m.player_kind("alexa_media","unrecognized","","group"),"group")
    def test_visibility(self):
        self.assertTrue(m.stable_visibility({},"id","echo"))
        self.assertFalse(m.stable_visibility({"auto_show":False},"id","echo"))
        self.assertFalse(m.stable_visibility({},"id","other"))
        self.assertFalse(m.stable_visibility({"visibility":{"id":False}},"id","group"))
        self.assertTrue(m.stable_visibility({"visibility":{"id":True}},"id","other"))
    def test_transport(self):
        self.assertEqual(m.transport_service("next"),"media_next_track")
        self.assertEqual(m.transport_service("previous"),"media_previous_track")
        self.assertEqual(m.transport_service("stop"),"media_stop")
    def test_group_requires_matching_track(self):
        a=SimpleNamespace(state="playing",attributes={"media_title":"Track","media_artist":"Artist","group_members":["g","a"]})
        g=SimpleNamespace(state="playing",attributes={"media_title":"Track","media_artist":"Artist","group_members":["g","a"]})
        ds={"g":{"group":True},"a":{"group":False}}
        self.assertEqual(m.observed_group("a",{"a":a,"g":g},ds,{}),"g")
        g.attributes["media_title"]="Different"
        self.assertEqual(m.observed_group("a",{"a":a,"g":g},ds,{}),"a")
    def test_song_hint_and_lyrics_search(self):
        self.assertIn("from the album Album",m.play_command({"song":"Track","artist":"Artist","album":"Album"},"Apple Music"))
        self.assertEqual(m.lyric_links("A & B","The Band")[1],"https://www.google.com/search?q=A%20%26%20B%20The%20Band%20lyrics%20Musixmatch")
if __name__=="__main__":unittest.main()
