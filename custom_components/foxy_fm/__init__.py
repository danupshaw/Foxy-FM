"""Foxy FM: event-driven local playback center."""
import asyncio
from datetime import datetime, timezone
from pathlib import Path
import json
import secrets

import aiohttp
from aiohttp import web
import voluptuous as vol
from homeassistant.components import frontend, panel_custom, webhook, websocket_api
from homeassistant.components.http import StaticPathConfig
from homeassistant.core import callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er, device_registry as dr
from homeassistant.components.media_player import MediaPlayerEntityFeature
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import async_track_state_change_event, async_call_later
from homeassistant.helpers.storage import Store

from .model import FIELDS, LIMIT, clean, apple_url, parse_apple, play_command, lyric_links, add_history, safe_art, import_history, track_key, timestamp, player_kind, stable_visibility, transport_service, observed_group

DOMAIN = "foxy_fm"
VERSION = "0.2.0"
PANEL = "foxy-fm"
STATIC = f"/foxy_fm_static/{VERSION}"
EVENT = "foxy_fm_updated"
DEFAULTS = {"provider":"Apple Music","device":"","group":"","volume":30,"autoplay":False,"logging":True,"aliases":{},"members":{},"visibility":{},"kinds":{},"auto_show":True}
UNAVAILABLE = {"unknown","unavailable"}

class Runtime:
    def __init__(self,hass,entry):
        self.hass,self.entry=hass,entry
        self.store=Store(hass,1,DOMAIN)
        self.data={"settings":dict(DEFAULTS),"history":[],"fields":dict.fromkeys(FIELDS,""),"webhook":secrets.token_urlsafe(32)}
        self.devices={}
        self.unsubscribe=None
        self.registry_unsub=None
        self.device_unsub=None
        self.last_command=None
        self.names={}
        self.identities={}
        self.notice_cancel=None
        self.pending_history=[]
        self.history_cancel=None
        self.rebind_cancel=None
        self.lock=asyncio.Lock()
        self.metrics={"events":0,"logged":0,"duplicate":0,"discoveries":0,"metadata_requests":0}
        self.active=True
    async def load(self):
        saved=await self.store.async_load()
        if isinstance(saved,dict):
            self.data.update(saved)
            self.data["settings"]={**DEFAULTS,**saved.get("settings",{})}
            self.data["history"]=saved.get("history",[])[:LIMIT]
            self.names=saved.get("names",{})
            self.identities=saved.get("identities",{})
            self.last_command=saved.get("last_command")
            for row in self.data["history"]:
                _,row["musixmatch_url"]=lyric_links(row.get("media_title"),row.get("artist"))
        await self.store.async_save(self.data)
    @callback
    def changed(self):
        self.store.async_delay_save(lambda:self.data,5)
        self.notice()
    @callback
    def notice(self):
        if self.active and self.notice_cancel is None:
            self.notice_cancel=async_call_later(self.hass,0.15,self.emit)
    @callback
    def emit(self,_now):
        self.notice_cancel=None
        if self.active:
            self.hass.bus.async_fire(EVENT,{})
    @callback
    def discover(self):
        """Registry inventory, with persistent identity and names available before media states."""
        settings=self.data["settings"]
        discovered={}
        registry=er.async_get(self.hass)
        devices=dr.async_get(self.hass)
        new_ids={}
        for e in registry.entities.values():
            if not e.entity_id.startswith("media_player.") or e.disabled_by:
                continue
            eid=e.entity_id
            identity=str(e.id)
            new_ids[identity]=eid
            old=self.identities.get(identity)
            if old and old!=eid:
                for key in ("device","group"):
                    if settings[key]==old: settings[key]=eid
                for key in ("aliases","members"):
                    if old in settings[key]: settings[key][eid]=settings[key].pop(old)
                for gid,members in settings["members"].items():
                    settings["members"][gid]=[eid if x==old else x for x in members]
            d=devices.async_get(e.device_id) if e.device_id else None
            st=self.hass.states.get(eid)
            attr=st.attributes if st else {}
            alias=settings["aliases"].get(eid)
            # Device name is Alexa's original command name; HA user name is the display label.
            name=clean(attr.get("friendly_name")) or clean(e.name) or clean(e.original_name) or clean(d.name_by_user if d else "") or clean(d.name if d else "") or self.names.get(identity) or eid.split(".",1)[1].replace("_"," ").title()
            if name!=eid: self.names[identity]=name
            kind=player_kind(e.platform,d.model if d else "",d.model_id if d else "",settings["kinds"].get(identity,""))
            if eid in settings["members"] and e.platform=="alexa_media": kind="group"
            label=alias or name
            command_name=alias or clean(d.name if d else "") or name
            discovered[eid]={"id":eid,"identity":identity,"name":label,"command_name":command_name,"kind":kind,"platform":e.platform,"group":kind=="group","alexa":e.platform=="alexa_media","visible":stable_visibility(settings,identity,kind)}
        self.identities.update(new_ids)
        self.data["identities"]=self.identities
        self.data["names"]=self.names
        old_keys=set(self.devices)
        self.devices=discovered
        self.metrics["discoveries"]+=1
        if set(discovered)!=old_keys or self.unsubscribe is None:
            if self.unsubscribe: self.unsubscribe()
            self.unsubscribe=async_track_state_change_event(self.hass,list(discovered),self.on_state) if discovered else None
        self.changed()
    @callback
    def registry_changed(self,event):
        if (event.event_type=="device_registry_updated" or str(event.data.get("entity_id","")).startswith("media_player.")) and self.rebind_cancel is None:
            self.rebind_cancel=async_call_later(self.hass,1,self.rebind)
    @callback
    def rebind(self,_now):
        self.rebind_cancel=None
        if self.active:
            self.discover()
    @callback
    def on_state(self,event):
        if not self.active:
            return
        new,old=event.data.get("new_state"),event.data.get("old_state")
        self.metrics["events"]+=1
        if not new: return
        d=self.devices.get(new.entity_id)
        if not d: return
        a,b=new.attributes,old.attributes if old else {}
        name=clean(a.get("friendly_name"))
        if name and name!=new.entity_id and name!=self.names.get(d["identity"]):
            self.names[d["identity"]]=name
            d["name"]=self.data["settings"]["aliases"].get(new.entity_id) or name
            self.changed()
        keys=("media_title","media_artist","media_album_name","entity_picture","volume_level","supported_features","group_members")
        if old is None or new.state!=old.state or any(a.get(k)!=b.get(k) for k in keys):
            if d["visible"]: self.notice()
        if not old or new.state!="playing" or not self.data["settings"]["logging"] or not d["alexa"]:
            return
        title,artist=clean(a.get("media_title")),clean(a.get("media_artist"))
        if not title or (old.state in ("playing","paused") and title==clean(b.get("media_title")) and artist==clean(b.get("media_artist"))) or old.state in UNAVAILABLE:
            return
        genius,musix=lyric_links(title,artist)
        row={"media_title":title,"artist":artist,"echo_used":d["name"],"source_id":d["id"],"timestamp":datetime.now(timezone.utc).isoformat(),"entity_picture":safe_art(a.get("entity_picture")),"lyrics_url":genius,"musixmatch_url":musix}
        # One bounded event-triggered batch lets either member or group report first.
        if len(self.pending_history)>=200:
            self.flush_history(None)
        self.pending_history.append(row)
        if self.history_cancel is None:
            self.history_cancel=async_call_later(self.hass,5,self.flush_history)
    @callback
    def flush_history(self,_now):
        if self.history_cancel:
            self.history_cancel()
            self.history_cancel=None
        rows,self.pending_history=self.pending_history,[]
        changed=False
        for row in rows:
            gid=observed_group(row["source_id"],self.hass.states,self.devices,self.data["settings"]["members"])
            d=self.devices.get(gid)
            current=self.hass.states.get(row["source_id"])
            if d and current and clean(current.attributes.get("media_title"))==row["media_title"] and clean(current.attributes.get("media_artist"))==row["artist"]:
                row["source_id"],row["echo_used"]=gid,d["name"]
            if add_history(self.data["history"],row):
                self.metrics["logged"]+=1
                changed=True
            else: self.metrics["duplicate"]+=1
        if changed: self.changed()
    def snapshot(self):
        devices=[]
        for d in sorted(self.devices.values(),key=lambda x:x["name"].casefold()):
            st=self.hass.states.get(d["id"])
            a=st.attributes if st else {}
            devices.append({**d,"state":st.state if st else "unavailable","title":clean(a.get("media_title")),"artist":clean(a.get("media_artist")),"album":clean(a.get("media_album_name")),"picture":safe_art(a.get("entity_picture")),"volume":a.get("volume_level"),"features":int(a.get("supported_features") or 0),"members":a.get("group_members") or []})
        return {"version":VERSION,"settings":self.data["settings"],"fields":self.data["fields"],"history":self.data["history"],"devices":devices,"metrics":self.metrics,"webhook":self.data["webhook"],"last_command":self.last_command}
    def target(self,device,group):
        d=self.devices.get(device)
        st=self.hass.states.get(device)
        if not d or d["group"] or not st or st.state in UNAVAILABLE:
            raise ValueError("Choose an available individual player.")
        if group:
            g=self.devices.get(group)
            if not g or not g["group"] or d["kind"]!="echo":
                raise ValueError("Choose a compatible Echo relay and speaker group.")
        return self.devices[group]["command_name"] if group else ""
    def supports(self,device,feature):
        st=self.hass.states.get(device)
        return bool(st and st.state not in UNAVAILABLE and int(st.attributes.get("supported_features") or 0)&int(feature))
    async def service(self,action,device,**data):
        record={"time":datetime.now(timezone.utc).isoformat(),"target":device,"name":self.devices.get(device,{}).get("name",device),"action":"media_player."+action,"command":data.get("media_content_id") or (str(round(data["volume_level"]*100))+"%" if "volume_level" in data else action),"status":"Sending"}
        self.last_command=record
        self.data["last_command"]=record
        self.changed()
        try:
            await self.hass.services.async_call("media_player",action,{"entity_id":device,**data},blocking=True)
            record["status"]="Submitted to Home Assistant"
        except Exception as exc:
            record["status"]="Failed: "+clean(str(exc),240)
            raise
        finally: self.changed()
    async def voice(self,device,message):
        if self.devices.get(device,{}).get("kind")!="echo":
            raise ValueError("Alexa voice commands require a compatible individual Echo.")
        await self.service("play_media",device,media_content_type="custom",media_content_id=message)
    def validated_settings(self,patch):
        if not isinstance(patch,dict) or set(patch)-set(DEFAULTS):
            raise ValueError("Unknown setting.")
        cfg={**self.data["settings"],**patch}
        if any(type(cfg[k]) is not bool for k in ("autoplay","logging","auto_show")) or type(cfg["volume"]) is not int or not 0<=cfg["volume"]<=100:
            raise ValueError("Invalid volume or toggle.")
        if any(not isinstance(cfg[k],str) for k in ("provider","device","group")) or not clean(cfg["provider"]) or len(cfg["provider"])>100:
            raise ValueError("Invalid provider or target.")
        if not isinstance(cfg["aliases"],dict) or len(cfg["aliases"])>200 or not isinstance(cfg["members"],dict) or len(cfg["members"])>100:
            raise ValueError("Invalid alias or membership mapping.")
        if not isinstance(cfg["visibility"],dict) or len(cfg["visibility"])>2000 or any(type(v) is not bool or not isinstance(k,str) for k,v in cfg["visibility"].items()):
            raise ValueError("Invalid player visibility.")
        if not isinstance(cfg["kinds"],dict) or len(cfg["kinds"])>2000 or any(not isinstance(k,str) or v not in ("echo","group","other") for k,v in cfg["kinds"].items()):
            raise ValueError("Invalid player type.")
        for eid,name in cfg["aliases"].items():
            if not isinstance(eid,str) or not isinstance(name,str) or not clean(name) or len(name)>100:
                raise ValueError("Aliases must map discovered entity IDs to names.")
        for gid,members in cfg["members"].items():
            if not isinstance(gid,str) or not isinstance(members,list) or len(members)>100 or any(not isinstance(e,str) or e==gid for e in members):
                raise ValueError("Group members must be discovered individual Echo IDs.")
        if cfg["device"] and cfg["device"] in self.devices and self.devices[cfg["device"]]["group"]:
            raise ValueError("Invalid individual Echo.")
        if cfg["group"] and cfg["group"] in self.devices and not (self.devices[cfg["group"]]["group"] or cfg["group"] in cfg["members"]):
            raise ValueError("Invalid group.")
        return cfg
    def validated_fields(self,fields):
        if not isinstance(fields,dict) or set(fields)-set(FIELDS) or any(not isinstance(v,str) for v in fields.values()):
            raise ValueError("Invalid music fields.")
        return {k:clean(fields.get(k),1000 if k=="command" else 300) for k in FIELDS}
    async def playback(self,action,cfg,fields,source=""):
        device,group,volume=cfg["device"],cfg["group"],cfg["volume"]
        F=MediaPlayerEntityFeature
        if action=="stop_all":
            failures=0
            targets=[d["id"] for d in self.devices.values() if d["visible"] and d["kind"] in ("echo","group") and self.hass.states.get(d["id"]) and self.hass.states.get(d["id"]).state=="playing" and self.supports(d["id"],F.STOP)]
            # Avoid sending duplicate commands to active group members.
            members=set()
            for gid in targets:
                if self.devices[gid]["group"]:
                    members.update(self.hass.states.get(gid).attributes.get("group_members") or [])
                    members.discard(gid)
            for eid in targets:
                if eid in members: continue
                try: await self.service("media_stop",eid)
                except (HomeAssistantError,ValueError): failures+=1
            if failures: raise ValueError(f"Stop request failed on {failures} targets.")
            return
        group_name=self.target(device,group)
        target=group or device
        if action in ("play","voice_only"):
            if self.devices[device]["kind"]!="echo":
                raise ValueError("Song and Alexa voice playback require an Echo. Use native transport for other players.")
            command=play_command(fields,cfg["provider"],group_name)
            if action=="play" and not fields.get("command"):
                if group_name:
                    # Preserve the proven group-volume command.
                    await self.voice(device,f"Set volume of {group_name} group to {volume} percent")
                elif self.supports(device,F.VOLUME_SET):
                    await self.service("volume_set",device,volume_level=volume/100)
            await self.voice(device,command)
        elif action=="volume":
            if group_name:
                await self.voice(device,f"Set volume of {group_name} group to {volume} percent")
            elif self.supports(device,F.VOLUME_SET):
                await self.service("volume_set",device,volume_level=volume/100)
            else: raise ValueError("This player does not support setting volume.")
        elif action in ("pause","resume","stop","next","previous"):
            feature={"pause":F.PAUSE,"resume":F.PLAY,"stop":F.STOP,"next":F.NEXT_TRACK,"previous":F.PREVIOUS_TRACK}[action]
            if self.supports(target,feature):
                await self.service(transport_service(action),target)
            elif group_name:
                verb={"next":"Play next track","previous":"Play previous track","stop":"Stop music","pause":"Pause music","resume":"Resume music"}[action]
                await self.voice(device,f"{verb} on the {group_name} group")
            else: raise ValueError("This player does not advertise that control.")
        elif action=="move":
            if not source or source==target or self.devices.get(source,{}).get("kind")!="echo":
                raise ValueError("Choose a different individual Echo that is currently playing.")
            src=self.hass.states.get(source)
            if not src or src.state!="playing":
                raise ValueError("The source Echo must currently be playing.")
            if group_name:
                await self.voice(source,"Move my music to "+group_name)
            else:
                if self.devices[device]["kind"]!="echo":
                    raise ValueError("Moving an Alexa queue requires a destination Echo.")
                await self.voice(source,"Pause")
                try: await self.voice(device,"Resume music here")
                except Exception as exc:
                    raise ValueError("Source pause was submitted but destination resume failed. Resume on the source if needed.") from exc
        else: raise ValueError("Unknown playback action.")
    async def metadata(self,url):
        url=apple_url(url)
        self.metrics["metadata_requests"]+=1
        session=async_get_clientsession(self.hass)
        async with session.get(url,allow_redirects=False,timeout=aiohttp.ClientTimeout(total=12),headers={"User-Agent":"Mozilla/5.0","Accept-Language":"en-US,en;q=0.9"}) as response:
            if response.status!=200:
                raise ValueError("Apple Music did not return a usable page.")
            body=bytearray()
            async for chunk in response.content.iter_chunked(32768):
                body.extend(chunk)
                if len(body)>2_000_000:
                    raise ValueError("Apple Music page exceeds the processing limit.")
        return await self.hass.async_add_executor_job(parse_apple,body.decode("utf-8",errors="replace"),url)
    async def share(self,payload):
        if not isinstance(payload,dict) or set(payload)-{"url","device","group","volume","play"}:
            raise ValueError("Invalid share fields.")
        if "play" in payload and type(payload["play"]) is not bool:
            raise ValueError("play must be true or false.")
        cfg=self.validated_settings({k:payload[k] for k in ("device","group","volume") if k in payload})
        self.target(cfg["device"],cfg["group"])
        fields=await self.metadata(payload.get("url"))
        self.data["fields"],self.data["settings"]=fields,cfg
        self.changed()
        if cfg["autoplay"] and payload.get("play") is True:
            await self.playback("play",cfg,fields)
        return {"fields":fields,"submitted":True}
    async def shutdown(self):
        self.active=False
        if self.pending_history: self.flush_history(None)
        for unsub in (self.unsubscribe,self.registry_unsub,self.device_unsub,self.rebind_cancel,self.notice_cancel,self.history_cancel):
            if unsub:
                unsub()
        await self.store.async_save(self.data)

def runtime(hass):
    r=hass.data.get(DOMAIN)
    if not r or not r.active:
        raise HomeAssistantError("Foxy FM is not loaded.")
    return r

@websocket_api.websocket_command({vol.Required("type"):"foxy_fm/get"})
@websocket_api.async_response
async def ws_get(hass,connection,msg):
    if not connection.user.is_admin:
        connection.send_error(msg["id"],"unauthorized","Administrator required.")
        return
    try:
        connection.send_result(msg["id"],runtime(hass).snapshot())
    except HomeAssistantError as exc:
        connection.send_error(msg["id"],"not_loaded",str(exc))

@websocket_api.websocket_command({vol.Required("type"):"foxy_fm/action",vol.Required("action"):str,vol.Optional("payload",default={}):dict})
@websocket_api.async_response
async def ws_action(hass,connection,msg):
    if not connection.user.is_admin:
        connection.send_error(msg["id"],"unauthorized","Administrator required.")
        return
    try:
        r=runtime(hass)
        action,p=msg["action"],msg["payload"]
        if r.lock.locked():
            raise ValueError("Another Foxy FM request is running.")
        async with r.lock:
            if action=="save":
                r.data["settings"]=r.validated_settings(p.get("settings",{}))
                if "fields" in p:
                    r.data["fields"]=r.validated_fields(p["fields"])
                r.discover()
                r.changed()
            elif action=="refresh":
                r.discover()
            elif action=="share":
                await r.share(p)
            elif action=="import":
                rows=import_history(p.get("history"))
                merged={ (track_key(x),x.get("source_id"),x.get("timestamp")):x for x in rows+r.data["history"] }
                r.data["history"]=sorted(merged.values(),key=lambda x:x.get("timestamp",""),reverse=True)[:LIMIT]
                r.changed()
            elif action in ("play","pause","resume","stop","move","volume","stop_all","next","previous","voice_only"):
                cfg=r.validated_settings(p.get("settings",{}))
                fields=r.validated_fields(p.get("fields",r.data["fields"]))
                await r.playback(action,cfg,fields,p.get("source",""))
                r.data["settings"],r.data["fields"]=cfg,fields
                r.changed()
            else:
                raise ValueError("Unknown action.")
        connection.send_result(msg["id"],r.snapshot())
    except (ValueError,HomeAssistantError,aiohttp.ClientError,asyncio.TimeoutError) as exc:
        connection.send_error(msg["id"],"request_failed",str(exc)[:300])

async def receive(hass,webhook_id,request):
    try:
        r=runtime(hass)
        if r.lock.locked():
            return web.json_response({"error":"busy"},status=409)
        if request.content_length is not None and request.content_length>8192:
            return web.json_response({"error":"request too large"},status=413)
        body=bytearray()
        async for chunk in request.content.iter_chunked(4096):
            body.extend(chunk)
            if len(body)>8192:
                return web.json_response({"error":"request too large"},status=413)
        payload=json.loads(body)
        async with r.lock:
            result=await r.share(payload)
        return web.json_response(result)
    except (ValueError,HomeAssistantError,aiohttp.ClientError,asyncio.TimeoutError) as exc:
        return web.json_response({"error":str(exc)[:300]},status=400)

async def async_setup(hass,config):
    websocket_api.async_register_command(hass,ws_get)
    websocket_api.async_register_command(hass,ws_action)
    integration_path = Path(__file__).parent
    await hass.http.async_register_static_paths(
        [
            StaticPathConfig(f"{STATIC}/panel.js", str(integration_path / "frontend" / "panel.js"), False),
            StaticPathConfig(f"{STATIC}/wordmark.png", str(integration_path / "brand" / "icon.png"), True),
        ]
    )
    return True

async def async_setup_entry(hass,entry):
    r=Runtime(hass,entry)
    await r.load()
    hass.data[DOMAIN]=r
    entry.runtime_data=r
    r.discover()
    r.registry_unsub=hass.bus.async_listen("entity_registry_updated",r.registry_changed)
    r.device_unsub=hass.bus.async_listen("device_registry_updated",r.registry_changed)
    webhook.async_register(hass,DOMAIN,"Foxy FM Apple Music share",r.data["webhook"],receive,local_only=True,allowed_methods=("POST",))
    await panel_custom.async_register_panel(hass,webcomponent_name="foxy-fm-panel",frontend_url_path=PANEL,module_url=f"{STATIC}/panel.js",sidebar_title="Foxy FM",sidebar_icon="mdi:fox",require_admin=True)
    return True

async def async_unload_entry(hass,entry):
    r=entry.runtime_data
    await r.shutdown()
    webhook.async_unregister(hass,r.data["webhook"])
    frontend.async_remove_panel(hass,PANEL)
    hass.data.pop(DOMAIN,None)
    return True
