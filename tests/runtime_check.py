"""Exercise runtime against real HA imports and a representative 0.1.0 store."""
import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch
from custom_components.foxy_fm import Runtime
from homeassistant.components.media_player import MediaPlayerEntityFeature as F

async def main():
    saved={"settings":{"provider":"Apple Music","device":"media_player.a","group":"","volume":42,"autoplay":False,"logging":True,"aliases":{},"members":{}},"fields":{"song":"Track","artist":"Artist","album":"","playlist":"","command":""},"history":[{"media_title":"Track","artist":"Artist","timestamp":"2026-01-01T00:00:00+00:00","echo_used":"A","source_id":"media_player.a","entity_picture":"","lyrics_url":"https://genius.com/Artist-Track-lyrics","musixmatch_url":"https://www.musixmatch.com/lyrics/Artist/Track"}],"webhook":"fixture-private-token"}
    st=SimpleNamespace(state="playing",attributes={"supported_features":int(F.PAUSE|F.PLAY|F.STOP|F.NEXT_TRACK|F.PREVIOUS_TRACK|F.VOLUME_SET|F.SHUFFLE_SET), "shuffle": False})
    hass=Mock()
    hass.states={"media_player.a":st,"media_player.b":st,"media_player.g":st}
    hass.services.async_call=AsyncMock()
    with patch("custom_components.foxy_fm.Store") as store:
        store.return_value.async_load=AsyncMock(return_value=saved)
        store.return_value.async_save=AsyncMock()
        r=Runtime(hass,None)
        await r.load()
        assert r.data["settings"]["volume"]==42 and r.data["fields"]["song"]=="Track"
        assert r.data["webhook"]=="fixture-private-token" and len(r.data["history"])==1
        assert r.data["history"][0]["media_title"]=="Track"
        assert r.data["settings"]["visibility"]=={} and r.data["settings"]["auto_show"] is True
        r.changed=Mock()
        r.devices={eid:{"id":eid,"kind":kind,"group":kind=="group","name":name,"command_name":name,"visible":True} for eid,kind,name in [("media_player.a","echo","A"),("media_player.b","echo","B"),("media_player.g","group","Group")]}
        r.data["settings"]["members"]["media_player.g"] = ["media_player.b"]
        cfg=dict(r.data["settings"],group="media_player.g")
        await r.playback("stop", cfg, r.data["fields"])
        assert hass.services.async_call.call_args.args == (
            "media_player", "play_media",
            {"entity_id": "media_player.b", "media_content_type": "custom",
             "media_content_id": "stop music"},
        )
        await r.playback("next", cfg, r.data["fields"])
        assert r.last_command["command"] == "play next track"
        await r.playback("pause", cfg, r.data["fields"])
        assert r.last_command["target"] == "media_player.b" and r.last_command["command"] == "pause music"
        await r.playback("resume", cfg, r.data["fields"])
        assert r.last_command["target"] == "media_player.b" and r.last_command["command"] == "resume music"
        started = hass.services.async_call.call_count
        await r.playback("play", cfg, r.data["fields"])
        assert hass.services.async_call.call_count == started + 1
        assert r.last_command["command"].endswith("on the Group from Apple Music")
        r.data["settings"]["members"].clear()
        try:
            await r.playback("stop", cfg, r.data["fields"])
        except ValueError as error:
            assert "member Echo" in str(error)
        else:
            raise AssertionError("Group stop must not target an unconfirmed Echo")
        r.data["settings"]["members"]["media_player.g"] = ["media_player.b"]
        await r.playback("stop", dict(cfg, group=""), r.data["fields"])
        assert hass.services.async_call.call_args.args[1] == "media_stop"
        await r.playback("move", dict(cfg, group=""), r.data["fields"], "media_player.b")
        assert r.last_command["target"] == "media_player.a"
        assert r.last_command["command"] == "Move music to B"
        await r.playback("move", dict(cfg, group=""), r.data["fields"], "media_player.g")
        assert r.last_command["command"] == "Move music to Group group"
        await r.playback("move", cfg, r.data["fields"], "media_player.b")
        assert r.last_command["command"] == "Move music to B"
        r.data["settings"]["members"]["media_player.g"] = ["media_player.a"]
        await r.playback("stop_all", cfg, r.data["fields"])
        assert [call.args[2]["entity_id"] for call in hass.services.async_call.call_args_list[-2:]] == [
            "media_player.a", "media_player.b"
        ]
        await r.toggle_shuffle("media_player.b", "media_player.a")
        assert hass.services.async_call.call_args.args == (
            "media_player", "shuffle_set", {"entity_id": "media_player.b", "shuffle": True},
        )
        await r.toggle_shuffle("media_player.g", "media_player.a")
        assert r.last_command["command"] == "Enable shuffle on the Group group"
        print("PASS: populated store, group voice transport, individual stop, move routing and diagnostics")
asyncio.run(main())
