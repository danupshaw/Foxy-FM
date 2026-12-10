"""Exercise runtime against real HA imports and a representative 0.1.0 store."""
import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch
from custom_components.foxy_fm import Runtime
from homeassistant.components.media_player import MediaPlayerEntityFeature as F

async def main():
    saved={"settings":{"provider":"Apple Music","device":"media_player.a","group":"","volume":42,"autoplay":False,"logging":True,"aliases":{},"members":{}},"fields":{"song":"Track","artist":"Artist","album":"","playlist":"","command":""},"history":[{"media_title":"Track","artist":"Artist","timestamp":"2026-01-01T00:00:00+00:00","echo_used":"A","source_id":"media_player.a","entity_picture":"","lyrics_url":"https://genius.com/Artist-Track-lyrics","musixmatch_url":"https://www.musixmatch.com/lyrics/Artist/Track"}],"webhook":"fixture-private-token"}
    st=SimpleNamespace(state="playing",attributes={"supported_features":int(F.PAUSE|F.PLAY|F.STOP|F.NEXT_TRACK|F.PREVIOUS_TRACK|F.VOLUME_SET)})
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
        cfg=dict(r.data["settings"],group="media_player.g")
        await r.playback("stop",cfg,r.data["fields"])
        assert hass.services.async_call.call_args.args[:2]==("media_player","media_stop")
        assert hass.services.async_call.call_args.args[2]["entity_id"]=="media_player.g"
        await r.playback("next",cfg,r.data["fields"])
        assert hass.services.async_call.call_args.args[1]=="media_next_track"
        cfg=dict(cfg,device="media_player.b",group="")
        await r.playback("move",cfg,r.data["fields"],"media_player.a")
        calls=hass.services.async_call.call_args_list
        assert calls[-2].args[2]["entity_id"]=="media_player.a" and calls[-2].args[2]["media_content_id"]=="Pause"
        assert calls[-1].args[2]["entity_id"]=="media_player.b" and calls[-1].args[2]["media_content_id"]=="Resume music here"
        assert r.last_command["target"]=="media_player.b"
        print("PASS: representative 0.1.0 store preserved, group stop/next, move source/destination, diagnostics")
asyncio.run(main())
