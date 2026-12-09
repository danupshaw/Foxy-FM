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
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import async_track_state_change_event, async_call_later
from homeassistant.helpers.storage import Store

from .model import FIELDS, LIMIT, clean, apple_url, parse_apple, play_command, lyric_links, add_history, safe_art, import_history, track_key, timestamp

DOMAIN = "foxy_fm"
VERSION = "0.1.0"
PANEL = "foxy-fm"
STATIC = f"/foxy_fm_static/{VERSION}/panel.js"
EVENT = "foxy_fm_updated"
DEFAULTS = {"provider":"Apple Music","device":"","group":"","volume":30,"autoplay":False,"logging":True,"aliases":{},"members":{}}
UNAVAILABLE = {"unknown","unavailable"}

class Runtime:
    def __init__(self,hass,entry):
        self.hass,self.entry=hass,entry
        self.store=Store(hass,1,DOMAIN)
        self.data={"settings":dict(DEFAULTS),"history":[],"fields":dict.fromkeys(FIELDS,""),"webhook":secrets.token_urlsafe(32)}
        self.devices={}
        self.unsubscribe=None
        self.registry_unsub=None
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
        await self.store.async_save(self.data)
    @callback
    def changed(self):
        self.store.async_delay_save(lambda:self.data,5)
        self.hass.bus.async_fire(EVENT,{})
    @callback
    def discover(self):
        """Rebuild inventory only at setup, registry change or explicit refresh."""
        settings=self.data["settings"]
        aliases=settings["aliases"]
        groups=settings["members"]
        discovered={}
        for e in er.async_get(self.hass).entities.values():
            if e.platform!="alexa_media" or not e.entity_id.startswith("media_player.") or e.disabled_by:
                continue
            s=self.hass.states.get(e.entity_id)
            name=(s.name if s else e.name or e.original_name or e.entity_id)
            group=e.entity_id in groups or "_group" in e.entity_id or name.lower().startswith("eg - ")
            label=aliases.get(e.entity_id) or (name[5:] if name.lower().startswith("eg - ") else name)
            discovered[e.entity_id]={"id":e.entity_id,"name":label,"group":group}
        self.devices=discovered
        self.metrics["discoveries"]+=1
        if self.unsubscribe:
            self.unsubscribe()
        self.unsubscribe=async_track_state_change_event(self.hass,list(discovered),self.on_state) if discovered else None
    @callback
    def registry_changed(self,event):
        if str(event.data.get("entity_id","")).startswith("media_player.") and self.rebind_cancel is None:
            self.rebind_cancel=async_call_later(self.hass,1,self.rebind)
    @callback
    def rebind(self,_now):
        self.rebind_cancel=None
        if self.active:
            self.discover()
            self.hass.bus.async_fire(EVENT,{})
    @callback
    def on_state(self,event):
        if not self.active:
            return
        new,old=event.data.get("new_state"),event.data.get("old_state")
        self.metrics["events"]+=1
        if not new or not old or new.state!="playing" or not self.data["settings"]["logging"]:
            return
        a,b=new.attributes,old.attributes
        title,artist=clean(a.get("media_title")),clean(a.get("media_artist"))
        if not title or (old.state=="playing" and title==clean(b.get("media_title")) and artist==clean(b.get("media_artist"))):
            return
        if old.state=="paused" and title==clean(b.get("media_title")) and artist==clean(b.get("media_artist")):
            return
        # Startup/availability transitions must not log a stale track.
        if old.state in UNAVAILABLE:
            return
        device=self.devices.get(new.entity_id)
        if not device:
            return
        source=device
        # Attribute only to a group when membership was explicitly configured and the group is playing the same full track.
        for gid,members in self.data["settings"]["members"].items():
            gs=self.hass.states.get(gid)
            if new.entity_id in members and gid in self.devices and gs and gs.state=="playing" and clean(gs.attributes.get("media_title"))==title and clean(gs.attributes.get("media_artist"))==artist:
                source=self.devices[gid]
                break
        genius,musix=lyric_links(title,artist)
        row={"media_title":title,"artist":artist,"echo_used":source["name"],"source_id":source["id"],"timestamp":datetime.now(timezone.utc).isoformat(),"entity_picture":safe_art(a.get("entity_picture")),"lyrics_url":genius,"musixmatch_url":musix}
        if add_history(self.data["history"],row):
            self.metrics["logged"]+=1
            self.changed()
        else:
            self.metrics["duplicate"]+=1
    def snapshot(self):
        devices=[]
        for d in sorted(self.devices.values(),key=lambda x:x["name"].casefold()):
            s=self.hass.states.get(d["id"])
            devices.append({**d,"state":s.state if s else "unavailable","title":clean(s.attributes.get("media_title")) if s else "","artist":clean(s.attributes.get("media_artist")) if s else ""})
        return {"version":VERSION,"settings":self.data["settings"],"fields":self.data["fields"],"history":self.data["history"],"devices":devices,"metrics":self.metrics,"webhook":self.data["webhook"]}
    def target(self,device,group):
        d=self.devices.get(device)
        if not d or d["group"] or not self.hass.states.get(device) or self.hass.states.get(device).state in UNAVAILABLE:
            raise ValueError("Choose an available individual Echo.")
        if group:
            g=self.devices.get(group)
            if not g or not g["group"]:
                raise ValueError("Choose a discovered speaker group or None.")
        return self.devices[group]["name"] if group else ""
    async def service(self,action,device,**data):
        await self.hass.services.async_call("media_player",action,{"entity_id":device,**data},blocking=True)
    async def voice(self,device,message):
        await self.service("play_media",device,media_content_type="custom",media_content_id=message)
    def validated_settings(self,patch):
        if not isinstance(patch,dict) or set(patch)-set(DEFAULTS):
            raise ValueError("Unknown setting.")
        cfg={**self.data["settings"],**patch}
        if any(type(cfg[k]) is not bool for k in ("autoplay","logging")) or type(cfg["volume"]) is not int or not 0<=cfg["volume"]<=100:
            raise ValueError("Invalid volume or toggle.")
        if any(not isinstance(cfg[k],str) for k in ("provider","device","group")) or not clean(cfg["provider"]) or len(cfg["provider"])>100:
            raise ValueError("Invalid provider or target.")
        if not isinstance(cfg["aliases"],dict) or len(cfg["aliases"])>200 or not isinstance(cfg["members"],dict) or len(cfg["members"])>100:
            raise ValueError("Invalid alias or membership mapping.")
        for eid,name in cfg["aliases"].items():
            if eid not in self.devices or not isinstance(name,str) or not clean(name) or len(name)>100:
                raise ValueError("Aliases must map discovered entity IDs to names.")
        for gid,members in cfg["members"].items():
            if gid not in self.devices or not isinstance(members,list) or not members or len(members)>100 or any(not isinstance(e,str) or e not in self.devices or self.devices[e]["group"] or e==gid for e in members):
                raise ValueError("Group members must be discovered individual Echo IDs.")
        if cfg["device"] and (cfg["device"] not in self.devices or self.devices[cfg["device"]]["group"]):
            raise ValueError("Invalid individual Echo.")
        if cfg["group"] and (cfg["group"] not in self.devices or not (self.devices[cfg["group"]]["group"] or cfg["group"] in cfg["members"])):
            raise ValueError("Invalid group.")
        return cfg
    def validated_fields(self,fields):
        if not isinstance(fields,dict) or set(fields)-set(FIELDS) or any(not isinstance(v,str) for v in fields.values()):
            raise ValueError("Invalid music fields.")
        return {k:clean(fields.get(k),1000 if k=="command" else 300) for k in FIELDS}
    async def playback(self,action,cfg,fields):
        device,group,volume=cfg["device"],cfg["group"],cfg["volume"]
        if action=="stop_all":
            failures=0
            for d in list(self.devices.values()):
                try:
                    await self.service("media_stop",d["id"])
                except (HomeAssistantError,ValueError):
                    failures+=1
            if failures:
                raise ValueError(f"Stop request failed on {failures} targets.")
            return
        group_name=self.target(device,group)
        if action in ("play","volume"):
            command=play_command(fields,cfg["provider"],group_name) if action=="play" else ""
            if group_name:
                await self.voice(device,f"Set volume of {group_name} group to {volume} percent")
            else:
                await self.service("volume_set",device,volume_level=volume/100)
            if action=="play":
                await self.voice(device,command)
        elif action in ("pause","resume","stop"):
            if group_name:
                await self.voice(device,f"{action} music on the {group_name} group")
            else:
                await self.service({"pause":"media_pause","resume":"media_play","stop":"media_stop"}[action],device)
        elif action=="move":
            await self.voice(device,"Move music to "+(group_name+" group" if group_name else self.devices[device]["name"]))
        else:
            raise ValueError("Unknown playback action.")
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
        for unsub in (self.unsubscribe,self.registry_unsub,self.rebind_cancel):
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
            elif action in ("play","pause","resume","stop","move","volume","stop_all"):
                cfg=r.validated_settings(p.get("settings",{}))
                fields=r.validated_fields(p.get("fields",r.data["fields"]))
                await r.playback(action,cfg,fields)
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
    await hass.http.async_register_static_paths([StaticPathConfig(STATIC,str(Path(__file__).parent/"frontend"/"panel.js"),False)])
    return True

async def async_setup_entry(hass,entry):
    r=Runtime(hass,entry)
    await r.load()
    hass.data[DOMAIN]=r
    entry.runtime_data=r
    r.discover()
    r.registry_unsub=hass.bus.async_listen("entity_registry_updated",r.registry_changed)
    webhook.async_register(hass,DOMAIN,"Foxy FM Apple Music share",r.data["webhook"],receive,local_only=True,allowed_methods=("POST",))
    await panel_custom.async_register_panel(hass,webcomponent_name="foxy-fm-panel",frontend_url_path=PANEL,module_url=STATIC,sidebar_title="Foxy FM",sidebar_icon="mdi:music",require_admin=True)
    return True

async def async_unload_entry(hass,entry):
    r=entry.runtime_data
    await r.shutdown()
    webhook.async_unregister(hass,r.data["webhook"])
    frontend.async_remove_panel(hass,PANEL)
    hass.data.pop(DOMAIN,None)
    return True
