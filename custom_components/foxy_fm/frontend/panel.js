/* Foxy FM 0.2.2 — native web component; no polling or external libraries. */
const VERSION="0.2.2";
const STYLE=":host{display:block;min-height:100%;background:var(--primary-background-color);color:var(--primary-text-color);font:inherit;--fox:#ff914d;--ink:#292523}*{box-sizing:border-box}main{max-width:1480px;margin:auto;padding:16px 18px 64px}header{padding:18px 20px;background:linear-gradient(115deg,#282321,#503128);border:1px solid #b76c3a;border-radius:20px;color:#fff0db}h1{font-size:30px;letter-spacing:1.5px;margin:0;color:#ffad72}h2{font-size:18px;margin:0 0 12px}h3{font-size:15px;margin:8px 0}small,.muted{color:var(--secondary-text-color)}header small{color:#f7c49d}nav,.actions{display:flex;gap:8px;flex-wrap:wrap;align-items:center}nav{position:sticky;top:0;z-index:2;background:var(--primary-background-color);padding:12px 0}button,input,select,textarea{font:inherit;color:var(--primary-text-color);background:var(--secondary-background-color);border:1px solid var(--divider-color);border-radius:10px;padding:10px;max-width:100%;min-width:0}button{padding:4px 9px;line-height:1.25;cursor:pointer;min-height:32px}button:hover,button:focus-visible{border-color:var(--fox)}button:disabled{opacity:.45;cursor:not-allowed}button.primary,button.active{background:#ba5625;color:white;border-color:#ff914d}button.danger{color:var(--error-color,#e45)}section,article{background:var(--card-background-color);border:1px solid var(--divider-color);border-radius:16px;padding:16px;margin:0 0 12px}section{box-shadow:0 2px 7px #0001}.columns{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:14px;align-items:start}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:10px}label{display:flex;flex-direction:column;gap:5px;margin:8px 0;font-weight:500}.check{display:flex;flex-direction:row;align-items:center;gap:8px}.check input{width:auto}input[type=range]{width:100%;accent-color:var(--fox)}a{color:var(--primary-color);text-decoration:underline}article{display:flex;gap:12px;padding:12px;align-items:center}article>div{flex:1;min-width:0}article img{width:64px;height:64px;object-fit:cover;border-radius:9px}p{margin:6px 0;overflow-wrap:anywhere}textarea{width:100%;min-height:72px}details{border-top:1px solid var(--divider-color);padding:12px 0}summary{cursor:pointer;font-weight:600}.row{display:flex;justify-content:space-between;align-items:center;gap:10px;padding:9px 0;border-bottom:1px solid var(--divider-color)}.row>div{min-width:0;flex:1}.row label{margin:0}.art{width:94px;height:94px;border-radius:10px;object-fit:cover}.now{display:flex;gap:12px;align-items:center}.now>div{flex:1;min-width:0}.status{min-height:22px;overflow-wrap:anywhere;color:var(--secondary-text-color)}code{word-break:break-all}.pill{border:1px solid var(--divider-color);padding:3px 9px;border-radius:15px;font-size:12px}iframe{width:100%;height:420px;border:1px solid var(--divider-color);border-radius:10px} @media(max-width:800px){.columns{grid-template-columns:1fr}main{padding:12px}h1{font-size:26px}}";
const BRAND_STYLE = `
  header { display: flex; align-items: center; gap: 14px; }
  .wordmark { width: clamp(56px, 12vw, 96px); height: auto; border-radius: 10px; }
  .command-copy { margin-top: 6px; }
  .device-section > summary { padding: 3px 0 12px; color: var(--primary-color); }
  .device-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; }
  .device-card { display: flex; flex-direction: column; gap: 8px; margin: 0; align-items: stretch; }
  .device-name { display: flex; flex-direction: column; gap: 3px; overflow-wrap: anywhere; }
  .device-name strong { font-size: 1rem; line-height: 1.2; }
  .device-card > select { width: 100%; margin-top: auto; min-height: 36px; padding: 6px 9px; font-weight: 600; }
  .device-card > select[data-visible="true"] {
    color: var(--success-color, #237940);
    border-color: var(--success-color, #237940);
    background: color-mix(in srgb, var(--success-color, #237940) 9%, var(--card-background-color));
  }
  .legacy-player { font-family: "Playwrite AU SA", "Segoe UI", sans-serif; }
  .legacy-player mini-media-player { display: block; }
  .device-advanced { padding: 6px 0 0; margin-top: 3px; border: 0; font-size: .875rem; }
  .device-advanced label { margin: 5px 0; }
  .device-picker-bar { display: flex; gap: 12px; justify-content: space-between; align-items: flex-end; flex-wrap: wrap; }
  .device-picker-bar label { margin: 0; }
  .move-controls { margin-top: 14px; border-top: 1px solid var(--divider-color); padding-top: 8px; }
  .move-controls label, .player-volume { flex-direction: row; align-items: center; flex-wrap: wrap; }
  .move-controls select { width: auto; max-width: 100%; }
  .player-volume input { width: min(12rem, 100%); padding: 0; }
  .player-card { display: block; }
  .player-card .actions { margin-top: 8px; }
  .history-item .actions { margin-top: 6px; }
  .history-item { padding: 8px 10px; margin-bottom: 8px; }
  .history-item img { width: 46px; height: 46px; }
  .players-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 320px), 1fr)); gap: 10px; }
  .players-grid article { margin: 0; }
  .floating-save { position: fixed; right: 20px; bottom: 20px; z-index: 3; box-shadow: 0 2px 10px #0004; }
  .floating-save[hidden] { display: none; }
  @media (max-width: 920px) { .device-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
  @media (max-width: 560px) { .device-grid { grid-template-columns: 1fr; } }
  @media (max-width: 480px) {
    .floating-save { bottom: max(14px, env(safe-area-inset-bottom)); right: 12px; }
    .device-picker-bar { gap: 8px; }
  }
`;
class FoxyFMPanel extends HTMLElement {
  constructor(){super();this.attachShadow({mode:"open"});this.data=null;this.busy=false;this.dirty=false;this.tab="player";this.generation=0;this.settingsDraft=null;this.historyLimit=30;this.nowKey="";this.refreshQueued=false;}
  set hass(h) {
    this._hass = h;
    for (const card of this.playersArea?.querySelectorAll(".legacy-player") || []) {
      this.updateMiniPlayers(card, h);
    }
    if (this.isConnected && !this.data && !this.loading) this.load();
  }
  connectedCallback(){if(this._hass)this.load();}
  disconnectedCallback(){this.generation++;if(this.unsub){this.unsub();this.unsub=null;}clearTimeout(this.timer);this.saveObserver?.disconnect();}
  el(tag,text,cls){const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e;}
  async load(){if(this.loading||!this._hass)return;this.loading=true;const g=this.generation;try{this.data=await this._hass.callWS({type:"foxy_fm/get"});if(!this.isConnected||g!==this.generation)return;this.render();if(!this.unsub){const u=await this._hass.connection.subscribeEvents(()=>this.queueRefresh(),"foxy_fm_updated");if(!this.isConnected||g!==this.generation)u();else this.unsub=u;}}catch(e){this.shadowRoot.replaceChildren(this.el("p",e.message||"Unable to load Foxy FM"));}finally{this.loading=false;}}
  queueRefresh(){if(!this.isConnected)return;if(this.busy||this.loading){this.refreshQueued=true;return;}clearTimeout(this.timer);this.timer=setTimeout(()=>this.refresh(),160);}
  async refresh(){if(!this.isConnected||this.busy||this.loading||!this.data)return;try{const old=this.data;const d=await this._hass.callWS({type:"foxy_fm/get"});if(!this.isConnected)return;this.data=d;const inventory=x=>JSON.stringify(x.devices.map(y=>[y.id,y.name,y.kind,y.visible]));if(inventory(old)!==inventory(d)&&!this.dirty){this.render();return;}this.drawNow();this.drawCommand();this.drawHistory();this.drawPlayers();}catch(e){if(this.status)this.status.textContent=e.message||"Refresh failed";}}
  button(label,fn,parent,cls){const b=this.el("button",label,cls);b.type="button";b.onclick=fn;parent.append(b);return b;}
  field(parent,label,key,value,type="text"){const l=this.el("label",label);const e=this.el("input");e.type=type;e.value=value??"";e.oninput=()=>{this.dirty=true;};l.append(e);parent.append(l);this.inputs[key]=e;return e;}
  select(parent,label,key,value,options){const l=this.el("label",label),s=this.el("select");for(const [id,name] of options){const o=this.el("option",name);o.value=id;s.append(o);}s.value=value||"";s.onchange=()=>{this.dirty=true;if(key==="device"||key==="group")this.drawSelected();};l.append(s);parent.append(l);this.inputs[key]=s;return s;}
  checkbox(parent,label,value,fn){const l=this.el("label",undefined,"check"),e=this.el("input");e.type="checkbox";e.checked=!!value;e.onchange=()=>{fn(e.checked);this.dirty=true;};l.append(e,this.el("span",label));parent.append(l);return e;}
  cfg(){const s={...(this.settingsDraft||this.data.settings)};for(const k of ["device","group","provider","group_wording"])if(this.inputs[k])s[k]=this.inputs[k].value;if(this.inputs.volume)s.volume=Number(this.inputs.volume.value);return s;}
  fields(){const f={...this.data.fields};for(const k of Object.keys(f))if(this.inputs[k])f[k]=this.inputs[k].value;return f;}
  async act(action, payload) {
    if (this.busy) return false;
    this.busy = true;
    this.status.textContent = "Submitting…";
    try {
      this.data = await this._hass.callWS({type: "foxy_fm/action", action, payload});
      this.dirty = false;
      this.settingsDraft = null;
      if (action === "player_control") {
        if (payload.control === "volume") this.playerVolumes?.delete(payload.target);
        this.drawPlayers();
      } else {
        this.render();
      }
      const messages = {save: "Preferences saved.", refresh: "Discovery refreshed.",
        share: "Metadata loaded.", import: "History imported."};
      this.status.textContent = messages[action] || "Request submitted to Home Assistant.";
      return true;
    } catch (error) {
      this.status.textContent = error.message || "Request failed.";
      return false;
    } finally {
      this.busy = false;
      if (this.refreshQueued) {
        this.refreshQueued = false;
        this.queueRefresh();
      }
    }
  }

  run(action){try{this.act(action,{settings:this.cfg(),fields:this.fields(),destination:this.inputs.destination?.value||""});}catch(e){this.status.textContent=e.message;}}
  art(parent,row,cls){if(!row.picture&&!row.entity_picture)return;const url=row.picture||row.entity_picture;try{const p=new URL(url);if(p.protocol!=="https:")return;const img=this.el("img",undefined,cls);img.src=p.href;img.loading="lazy";img.referrerPolicy="no-referrer";img.alt="Album artwork";parent.append(img);}catch{}}
  link(parent,label,url){try{const p=new URL(url);if(p.protocol!=="https:"||!["genius.com","www.google.com","music.apple.com"].includes(p.hostname))return;const a=this.el("a",label);a.href=p.href;a.target="_blank";a.rel="noopener noreferrer";parent.append(a);}catch{}}
  lyrics(parent, row) {
    const title = row.media_title || row.title || "";
    const artist = row.artist || "";
    this.link(parent, "Genius", row.lyrics_url || "https://genius.com/" +
      encodeURIComponent((artist + "-" + title).replace(/\s+/g, "-")) + "-lyrics");
    this.link(parent, "Search for lyrics", row.musixmatch_url || "https://www.google.com/search?q=" +
      encodeURIComponent(title + " " + artist + " lyrics Musixmatch"));
    this.link(parent, "Apple Music artist", "https://music.apple.com/us/search?term=" +
      encodeURIComponent(artist));
  }

  loadTrack(row) {
    if (this.busy) return;
    const track = {song: row.media_title || row.title || "", artist: row.artist || "",
                   album: row.album || "", playlist: "", command: ""};
    if (this.tab !== "player") {
      this.data.fields = track;
      this.tab = "player";
      this.render();
    }
    for (const [key, value] of Object.entries(track)) this.inputs[key].value = value;
    this.dirty = true;
    this.feedbackAtControls("Loaded " + track.song + ". Press Play when ready.", this.inputs.song);
  }

  feedbackAtControls(message, field) {
    this.status.textContent = message;
    this.controlsFeedback.textContent = message;
    field.scrollIntoView?.({block: "center"});
    field.focus({preventScroll: true});
  }

  drawHistory() {
    const area = this.historyArea;
    if (!area || !this.data) return;
    const key = JSON.stringify([this.historyLimit, this.data.history]);
    if (this.historyKey === key) return;
    this.historyKey = key;
    area.replaceChildren();
    for (const row of this.data.history.slice(0, this.historyLimit)) {
      const item = this.el("article", undefined, "history-item");
      this.art(item, row);
      const detail = this.el("div");
      detail.append(this.el("strong", row.media_title), this.el("p",
        [row.artist, row.echo_used, new Date(row.timestamp).toLocaleString()].filter(Boolean).join(" · "), "muted"));
      const actions = this.el("div", undefined, "actions");
      this.button("Load into Controls", () => this.loadTrack(row), actions);
      this.lyrics(actions, row);
      detail.append(actions);
      item.append(detail);
      area.append(item);
    }
    if (!this.data.history.length) area.append(this.el("p", "No playback history yet."));
    if (this.data.history.length > this.historyLimit) {
      this.button("Show more", () => { this.historyLimit += 30; this.drawHistory(); }, area);
    }
  }
  visible(){return this.data.devices.filter(d=>d.visible);}
  drawCommand(){if(!this.commandArea)return;const c=this.data.last_command;const k=JSON.stringify(c);if(this.commandKey===k)return;this.commandKey=k;this.commandArea.replaceChildren();if(!c){this.commandArea.append(this.el("p","No command sent yet.","muted"));return;}this.commandArea.append(this.el("strong",c.name+" · "+c.status),this.el("p",c.command),this.el("small",c.action+" → "+c.target+" · "+new Date(c.time).toLocaleString()));this.button("Copy command",async()=>{try{await navigator.clipboard.writeText(c.command);this.status.textContent="Copied command.";}catch{this.status.textContent="Copy unavailable; select the command text.";}},this.commandArea,"command-copy");}
  drawSelected(){if(!this.selectedArea)return;this.updateMoveControls();const id=this.inputs.group?.value||this.inputs.device?.value;const d=this.data.devices.find(x=>x.id===id);const k=JSON.stringify(d||null);if(k===this.selectedKey)return;this.selectedKey=k;this.selectedArea.replaceChildren();if(!d){this.selectedArea.append(this.el("p","Select a player.","muted"));return;}this.mediaCard(this.selectedArea,d);}
  mediaCard(parent,d){const row=this.el("div",undefined,"now");this.art(row,d,"art");const info=this.el("div");info.append(this.el("strong",d.name),this.el("p",(d.title||"No active track")+(d.artist?" · "+d.artist:"")),this.el("small",d.state+(d.volume!=null?" · "+Math.round(d.volume*100)+"%":"")));row.append(info);parent.append(row);if(d.title){const links=this.el("div",undefined,"actions");this.lyrics(links,d);parent.append(links);}}
  drawNow() {
    if (!this.nowArea) return;
    const playing = this.visible().filter(d => ["playing", "paused"].includes(d.state) && d.title);
    const key = JSON.stringify(playing);
    if (key !== this.nowKey) {
      this.nowKey = key;
      this.nowArea.replaceChildren();
      if (!playing.length) {
        this.nowArea.append(this.el("p", "No visible players are currently playing or paused.", "muted"));
      }
      for (const player of playing) {
        const card = this.el("article");
        const body = this.el("div");
        this.mediaCard(body, player);
        const actions = this.el("div", undefined, "actions");
        this.button("Load track", () => this.loadTrack(player), actions);
        this.button("Use as playback target", () => {
          if (this.busy) return;
          if (!player.group) this.inputs.device.value = player.id;
          this.inputs.group.value = player.group ? player.id : "";
          this.dirty = true;
          this.drawSelected();
          this.feedbackAtControls("Playback target set to " + player.name + ".",
            player.group ? this.inputs.group : this.inputs.device);
        }, actions);
        body.append(actions);
        card.append(body);
        this.nowArea.append(card);
      }
    }
    this.drawSelected();
  }
  player(main){const columns=this.el("div",undefined,"columns"),left=this.el("div"),right=this.el("div");columns.append(left,right);main.append(columns);const sec=this.el("section");left.append(sec);sec.append(this.el("h2","🎵 Music controls"));const grid=this.el("div",undefined,"grid");sec.append(grid);const s=this.data.settings,vs=this.visible();this.select(grid,"Player / Alexa relay","device",s.device,[["","Choose a player"],...vs.filter(d=>!d.group).map(d=>[d.id,d.name+(["unavailable","unknown"].includes(d.state)?" (offline)":"")])]);this.select(grid,"Echo speaker group","group",s.group,[["","Individual player"],...vs.filter(d=>d.group).map(d=>[d.id,d.name])]);const vol=this.field(sec,"Volume — "+s.volume+"%","volume",s.volume,"range");vol.min=0;vol.max=100;vol.step=1;vol.oninput=()=>{vol.parentElement.firstChild.textContent="Volume — "+vol.value+"%";this.dirty=true;};const vactions=this.el("div",undefined,"actions");sec.append(vactions);this.button("Set volume",()=>this.run("volume"),vactions);const music=this.el("div",undefined,"grid");sec.append(music);for(const k of ["song","artist","album","playlist"])this.field(music,k[0].toUpperCase()+k.slice(1),k,this.data.fields[k]);this.field(sec,"Custom Alexa command (overrides music fields)","command",this.data.fields.command);const a=this.el("div",undefined,"actions");sec.append(a);for(const [label,action,cl] of [["▶ Play","play","primary"],["⏮ Previous","previous",""],["⏸ Pause","pause",""],["▶ Resume","resume",""],["⏭ Next","next",""],["⏹ Stop","stop",""],["Stop all visible Echos","stop_all","danger"]])this.button(label,()=>{if(action==="stop_all"&&!confirm("Stop all currently playing visible Echo devices/groups?"))return;this.run(action);},a,cl);this.button("Clear music fields",()=>{for(const k of ["song","artist","album","playlist","command"])this.inputs[k].value="";this.dirty=true;},a);this.button("Save without playing",()=>this.run("save"),a);sec.append(this.el("small","Save your player, volume and music fields for next time."));
    this.controlsFeedback = this.el("p", undefined, "muted");
    this.controlsFeedback.setAttribute("role", "status");
    sec.append(this.controlsFeedback);
    const move = this.el("div", undefined, "move-controls");
    move.append(this.el("h3", "Move music"), this.el("small", "Choose where to move playback from the player or group selected above."));
    this.select(move, "Destination", "destination", this.moveDestination, []);
    this.inputs.destination.onchange = () => {
      this.moveDestination = this.inputs.destination.value;
      this.moveButton.disabled = !this.moveDestination;
    };
    this.moveButton = this.button("Move music", () => this.run("move"), move);
    sec.append(move);
    const apple=this.el("section");left.append(apple);apple.append(this.el("h2","Apple Music share"));const url=this.field(apple,"Paste Apple Music URL","apple_url","");this.button("Fetch metadata (no autoplay)",()=>{try{const c=this.cfg();this.act("share",{url:url.value,device:c.device,group:c.group,volume:c.volume,play:false});}catch(e){this.status.textContent=e.message;}},apple);
    const selected=this.el("section");right.append(selected);selected.append(this.el("h2","Selected player"));this.selectedArea=this.el("div");selected.append(this.selectedArea);const now=this.el("section");right.append(now);now.append(this.el("h2","Now playing"));this.nowArea=this.el("div");now.append(this.nowArea);const cmd=this.el("section");right.append(cmd);cmd.append(this.el("h2","Last command sent"));this.commandArea=this.el("div");cmd.append(this.commandArea);this.drawNow();this.drawCommand();
  }
  updateMoveControls() {
    const select = this.inputs.destination;
    if (!select) return;
    const source = this.inputs.group.value || this.inputs.device.value;
    const destinations = this.data.devices.filter(d => d.id !== source && (d.kind === "echo" || d.group));
    const key = JSON.stringify([source, destinations.map(d => [d.id, d.name, d.group, ["unavailable", "unknown"].includes(d.state)])]);
    if (key === this.moveKey) return;
    this.moveKey = key;
    select.replaceChildren();
    const placeholder = this.el("option", "Choose an Echo or group");
    placeholder.value = "";
    select.append(placeholder);
    for (const [label, isGroup] of [["Echo speakers", false], ["Speaker groups", true]]) {
      const group = this.el("optgroup");
      group.label = label;
      for (const player of destinations.filter(d => d.group === isGroup)) {
        const option = this.el("option", player.name);
        option.value = player.id;
        option.disabled = !player.group && ["unavailable", "unknown"].includes(player.state);
        group.append(option);
      }
      if (group.children.length) select.append(group);
    }
    const available = destinations.some(d => d.id === this.moveDestination &&
      (d.group || !["unavailable", "unknown"].includes(d.state)));
    select.value = available ? this.moveDestination : "";
    const canMove = this.data.devices.some(d => d.id === source &&
      (d.group || (d.kind === "echo" && !["unavailable", "unknown"].includes(d.state))));
    select.disabled = !canMove || !destinations.length;
    this.moveButton.disabled = select.disabled || !select.value;
  }

  loadMiniMediaPlayer() {
    if (this.miniPlayerLoad || customElements.get("mini-media-player")) return;
    this.miniPlayerLoad = (async () => {
      try {
        const resources = await this._hass.callWS({type: "lovelace/resources"});
        const matching = resources.find(resource => {
          if (resource.type !== "module") return false;
          const url = new URL(resource.url, location.origin);
          return url.origin === location.origin &&
            /(?:^|\/)mini-media-player(?:-bundle)?\.js$/.test(url.pathname);
        });
        if (matching) await import(new URL(matching.url, location.origin).href);
      } catch {
        // An installation without the optional dashboard resource uses Foxy FM's built-in controls.
      }
      if (this.playersArea && customElements.get("mini-media-player")) this.drawPlayers();
    })();
  }

  mountMiniPlayers(card, player, summary, nativeControls) {
    if (!customElements.get("mini-media-player") || !this._hass?.states?.[player.id]) return;
    const legacy = this.el("div", undefined, "legacy-player");
    legacy.hidden = true;
    const fallback = () => {
      summary.hidden = nativeControls.hidden = false;
      legacy.remove();
    };
    try {
      const base = {type: "custom:mini-media-player", entity: player.id, group: true,
                    volume_stateless: false, toggle_power: true, source: "icon", info: "scroll"};
      const cover = this.el("mini-media-player");
      cover.setConfig({...base, artwork: "full-cover", hide: {power: true, source: true, name: true,
        icon: true, info: true, controls: true, volume: true, progress: true}});
      const controls = this.el("mini-media-player");
      controls.setConfig({...base, name: player.name, artwork: "none", hide: {power: true, source: true,
        progress: true, shuffle: player.group, controls: player.group, volume: player.group}});
      legacy.addEventListener("foxy-mini-player-error", fallback, {once: true});
      legacy.append(cover, controls);
      card.prepend(legacy);
      this.updateMiniPlayers(legacy, this._hass);
      Promise.all([cover.updateComplete, controls.updateComplete]).then(() => {
        if (!legacy.isConnected) return;
        if (!controls.shadowRoot?.querySelector("ha-card")) {
          fallback();
          return;
        }
        legacy.hidden = false;
        summary.hidden = true;
        nativeControls.hidden = !player.group;
      }).catch(fallback);
    } catch {
      fallback();
    }
  }

  updateMiniPlayers(container, hass) {
    const failed = () => container.dispatchEvent(new Event("foxy-mini-player-error"));
    for (const card of container.querySelectorAll("mini-media-player")) {
      try {
        card.hass = hass;
        card.updateComplete?.catch(failed);
      } catch {
        failed();
        return;
      }
    }
  }

  drawPlayers() {
    if (!this.playersArea) return;
    const players = this.visible();
    const miniRegistered = Boolean(customElements.get("mini-media-player"));
    const key = JSON.stringify(players.map(player => [player, miniRegistered && Boolean(this._hass?.states?.[player.id])]));

    if (this.playersKey === key) return;
    this.playersKey = key;
    const active = this.shadowRoot.activeElement;
    const focusedId = active?.closest("[data-player]")?.dataset.player;
    const focusedControl = active?.dataset.control;
    this.playersArea.replaceChildren();
    if (!players.length) this.playersArea.append(this.el("p", "Choose players in Device Selection."));
    for (const player of players) {
      const card = this.el("article", undefined, "player-card");
      card.dataset.player = player.id;
      const summary = this.el("div");
      this.mediaCard(summary, player);
      const nativeControls = this.el("div");
      const actions = this.el("div", undefined, "actions");
      const send = (control, volume) => this.act("player_control", {target: player.id, control, volume});
      for (const [control, label] of [["resume", "Play"], ["previous", "Previous"], ["pause", "Pause"],
                                      ["stop", "Stop"], ["next", "Next"], ["shuffle", "Shuffle"]]) {
        const button = this.button(label, () => send(control), actions);
        button.dataset.control = control;
        button.disabled = !player.controls.includes(control);
        button.setAttribute("aria-label", label + " on " + player.name);
        if (control === "shuffle" && !button.disabled) {
          button.setAttribute("aria-pressed", String(player.shuffle));
        }
      }
      const volume = this.el("input");
      volume.type = "range";
      volume.min = 0;
      volume.max = 100;
      volume.value = this.playerVolumes?.get(player.id) ?? Math.round((player.volume ?? this.data.settings.volume / 100) * 100);
      volume.disabled = !player.controls.includes("volume");
      volume.dataset.control = "volume";
      volume.setAttribute("aria-label", "Volume on " + player.name);
      const label = this.el("label", player.volume == null && !this.playerVolumes?.has(player.id) ?
        "Volume" : "Volume " + volume.value + "%", "player-volume");
      volume.oninput = () => {
        this.playerVolumes ??= new Map();
        this.playerVolumes.set(player.id, volume.value);
        label.firstChild.textContent = "Volume " + volume.value + "%";
      };
      const set = this.button("Set volume", () => send("volume", Number(volume.value)), label);
      set.dataset.control = "set-volume";
      set.disabled = volume.disabled;
      label.insertBefore(volume, set);
      nativeControls.append(actions, label);
      card.append(summary, nativeControls);
      this.playersArea.append(card);
      this.mountMiniPlayers(card, player, summary, nativeControls);
      if (focusedId === player.id && focusedControl) {
        card.querySelector('[data-control="' + focusedControl + '"]')?.focus({preventScroll: true});
      }
    }
  }

  deviceSelection(main) {
    this.settingsDraft ??= structuredClone(this.data.settings);
    this.deviceFolds ??= new Map();
    const settings = this.settingsDraft;
    const section = this.el("section");
    section.append(this.el("h2", "Device Selection"));
    main.append(section);
    const fields = this.el("div", undefined, "grid");
    section.append(fields);
    const search = this.field(fields, "Search players", "device_search", this.deviceSearch, "search");
    search.placeholder = "Name, room, model, or entity ID";
    const show = this.select(fields, "Show", "device_filter", this.deviceFilter || "all",
      [["all", "All discovered"], ["visible", "Shown in Foxy FM"], ["hidden", "Hidden"]]);
    const group = this.select(fields, "Group by", "device_group", this.deviceGroup || "type",
      [["type", "Player type"], ["area", "Room or area"], ["name", "Name A–Z"]]);
    const bar = this.el("div", undefined, "device-picker-bar");
    section.append(bar);
    const actions = this.el("div", undefined, "actions");
    bar.append(actions);
    this.button("Refresh discovery", () => this.refreshDiscovery(), actions);
    const discard = this.button("Discard changes", () => {
      this.settingsDraft = null;
      this.dirty = false;
      this.render();
    }, actions);
    const saveSelection = () => this.act("save", {settings: this.settingsDraft});
    const save = this.button("Save selection", saveSelection, actions, "primary");
    const floating = this.button("Save selection", saveSelection, main, "primary floating-save");
    floating.hidden = true;
    floating.setAttribute("aria-label", "Save selection (floating)");
    this.saveObserver = new IntersectionObserver(([entry]) => {
      floating.hidden = !this.dirty || entry.isIntersecting || entry.boundingClientRect.top > 0;
    });
    this.saveObserver.observe(save);

    const count = this.el("p", undefined, "muted");
    const list = this.el("div");
    section.append(count, list);
    const isShown = d => settings.visibility[d.identity] ?? (d.group || (d.kind === "echo" && settings.auto_show));
    const matches = () => this.data.devices.filter(d => {
      const query = search.value.trim().toLowerCase();
      return [d.name, d.friendly_name, d.area, d.model, d.id, settings.aliases[d.id]].some(
        name => name?.toLowerCase().includes(query)) &&
        (show.value === "all" || (show.value === "visible") === d.visible);
    });
    const sync = () => {
      save.disabled = floating.disabled = discard.disabled = !this.dirty;
      floating.hidden = !this.dirty || save.getBoundingClientRect().bottom > 0;
      count.textContent = this.data.devices.filter(isShown).length + " shown · " + matches().length + " matching";
    };
    const changed = () => {
      this.dirty = true;
      sync();
    };
    const draw = () => {
      list.replaceChildren();
      const devices = matches();
      const typeNames = {echo: "Echo speakers", group: "Speaker groups", other: "Other media players"};
      const groups = new Map();
      for (const device of devices) {
        const name = group.value === "type" ? typeNames[device.kind] :
          group.value === "area" ? device.area || "Unassigned" : "Players";
        if (!groups.has(name)) groups.set(name, []);
        groups.get(name).push(device);
      }
      for (const [name, rows] of [...groups].sort(([a], [b]) => a.localeCompare(b))) {
        const details = this.el("details", undefined, "device-section");
        const foldKey = group.value + ":" + name;
        details.open = this.deviceFolds.get(foldKey) ?? true;
        details.ontoggle = () => this.deviceFolds.set(foldKey, details.open);
        details.append(this.el("summary", name + " · " + rows.length));
        const grid = this.el("div", undefined, "device-grid");
        for (const device of rows) {
          const card = this.el("article", undefined, "device-card");
          const description = this.el("div", undefined, "device-name");
          description.append(this.el("strong", device.name));
          const metadata = [device.area, typeNames[device.kind], device.model].filter(Boolean);
          if (device.friendly_name && device.friendly_name !== device.name) metadata.unshift(device.friendly_name);
          description.append(this.el("small", metadata.join(" · "), "muted"),
            this.el("small", device.id, "muted"));
          card.append(description);
          if (device.alexa) this.deviceOptions(description, device, settings, changed);
          const visibility = this.el("select");
          visibility.setAttribute("aria-label", "Visibility for " + device.name);
          for (const [value, label] of [["true", "Shown in Foxy FM"], ["false", "Hidden in Foxy FM"]]) {
            const option = this.el("option", label);
            option.value = value;
            visibility.append(option);
          }
          visibility.value = String(isShown(device));
          visibility.dataset.visible = visibility.value;
          visibility.onchange = () => {
            settings.visibility[device.identity] = visibility.value === "true";
            visibility.dataset.visible = visibility.value;
            changed();
          };
          card.append(visibility);
          grid.append(card);
        }
        details.append(grid);
        list.append(details);
      }
      if (!devices.length) list.append(this.el("p", "No matching players."));
      sync();
    };
    search.oninput = () => { this.deviceSearch = search.value; draw(); };
    show.onchange = () => { this.deviceFilter = show.value; draw(); };
    group.onchange = () => { this.deviceGroup = group.value; draw(); };
    draw();
  }

  deviceOptions(parent, device, settings, changed) {
    const details = this.el("details", undefined, "device-advanced");
    details.append(this.el("summary", "Alexa options"));
    const alias = this.field(details, "Alexa command name (optional)", "alias_" + device.id, settings.aliases[device.id]);
    alias.oninput = () => {
      if (alias.value.trim()) settings.aliases[device.id] = alias.value.trim();
      else delete settings.aliases[device.id];
      changed();
    };
    const kind = this.select(details, "Player type", "kind_" + device.id, settings.kinds[device.identity],
      [["", "Automatic"], ["echo", "Individual Echo"], ["group", "Speaker group"], ["other", "Other"]]);
    kind.onchange = () => {
      if (kind.value) settings.kinds[device.identity] = kind.value;
      else delete settings.kinds[device.identity];
      changed();
    };
    if (device.group) {
      const members = this.el("details");
      members.append(this.el("summary", "Confirm group members"));
      for (const member of this.data.devices.filter(d => d.kind === "echo")) {
        this.checkbox(members, member.name, (settings.members[device.id] || []).includes(member.id), value => {
          const selected = new Set(settings.members[device.id] || []);
          if (value) selected.add(member.id);
          else selected.delete(member.id);
          if (selected.size) settings.members[device.id] = [...selected];
          else delete settings.members[device.id];
          changed();
        });
      }
      details.append(members);
    }
    parent.append(details);
  }

  refreshDiscovery() {
    if (this.dirty && !confirm("Discard unsaved device selection changes?")) return;
    this.act("refresh", {});
  }

  settings(main) {
    this.settingsDraft ??= structuredClone(this.data.settings);
    const settings = this.settingsDraft;
    const section = this.el("section");
    main.append(section);
    section.append(this.el("h2", "Playback preferences"));
    this.field(section, "Alexa music provider phrase", "provider", settings.provider);
    this.select(section, "Speaker group request wording", "group_wording", settings.group_wording,
      [["destination_first", "Group before music provider"], ["provider_first", "Music provider before group"]]);
    section.append(this.el("small", "Match how you ask Alexa to play on your groups. Use your exact music provider name above."));
    this.checkbox(section, "Let the Apple Music Shortcut start playback", settings.autoplay, value => settings.autoplay = value);
    section.append(this.el("small", "When off, a share only loads track details. When on, the Shortcut can start playback by sending play=true."));
    this.checkbox(section, "Show newly discovered Echo speakers automatically", settings.auto_show, value => settings.auto_show = value);
    this.checkbox(section, "Record Alexa playback history", settings.logging, value => settings.logging = value);
    this.button("Save settings", () => this.act("save", {settings: this.cfg()}), section, "primary");
    const diagnostics = this.el("details");
    diagnostics.append(this.el("summary", "Performance counters"), this.el("p", JSON.stringify(this.data.metrics)));
    section.append(diagnostics);
  }
  render(){if(!this.data)return;this.inputs={};this.saveObserver?.disconnect();this.historyArea=this.nowArea=this.selectedArea=this.commandArea=this.playersArea=null;this.playersKey=this.moveKey="";this.historyKey=this.nowKey=this.selectedKey=this.commandKey="";const root=this.shadowRoot;root.replaceChildren();root.append(this.el("style",STYLE + BRAND_STYLE));const main=this.el("main");root.append(main);const header=this.el("header");const wordmark = this.el("img", undefined, "wordmark");
    wordmark.src = `/foxy_fm_static/${VERSION}/wordmark.png`;
    wordmark.alt = "";
    wordmark.width = wordmark.height = 256;
    const heading = this.el("div");
    heading.append(this.el("h1", "Foxy FM"), this.el("small", "Your music • Your players • " + VERSION));
    header.append(wordmark, heading);
    main.append(header);const nav=this.el("nav");for(const t of ["player","players","history","devices","settings","guide"])this.button(t==="player"?"Controls":t==="devices"?"Device Selection":t[0].toUpperCase()+t.slice(1),()=>{if(this.busy||(this.dirty&&!confirm("Discard unsaved changes?")))return;this.dirty=false;this.settingsDraft=null;this.tab=t;this.render();},nav,this.tab===t?"active":"").setAttribute("aria-pressed", String(this.tab === t));main.append(nav);this.status=this.el("p","","status");this.status.setAttribute("role","status");main.append(this.status);
    if(this.tab==="player")this.player(main);
    if (this.tab === "players") {
      const section = this.el("section");
      section.append(this.el("h2", "Players"));
      this.playersArea = this.el("div", undefined, "players-grid");
      section.append(this.playersArea);
      main.append(section);
      this.loadMiniMediaPlayer();
      this.drawPlayers();
    }
    if (this.tab === "devices") this.deviceSelection(main);
    if(this.tab==="settings")this.settings(main);
    if(this.tab==="history"){const sec=this.el("section");main.append(sec);sec.append(this.el("h2","Recently played"));this.historyArea=this.el("div");sec.append(this.historyArea);this.drawHistory();const imp=this.el("details");imp.append(this.el("summary","Import legacy history"));const input=this.el("input");input.type="file";input.accept=".json,application/json";imp.append(this.el("p","Import a copy of legacy playback_history.json (max 2 MB)."),input);this.button("Import history",async()=>{try{const file=input.files[0];if(!file||file.size>2000000)throw Error("Choose a JSON file under 2 MB.");await this.act("import",{history:JSON.parse(await file.text())});}catch(e){this.status.textContent=e.message;}},imp);sec.append(imp);}
    if(this.tab==="guide"){const sec=this.el("section");main.append(sec);sec.append(this.el("h2","Apple Music Shortcut"),this.el("p","Share Sheet → Get URLs from Input → Get First Item → Get Contents of URL (POST, JSON). Send url, optional device/group entity IDs, volume and play. Set play=false until tested."),this.el("p","Private local-network/VPN webhook. Do not share this address."));const code=this.el("textarea");code.readOnly=true;code.value=location.origin+"/api/webhook/"+this.data.webhook;sec.append(code,this.el("p","Choose an individual Echo to relay group commands. Use an empty group string for individual playback. Keep legacy packages until migration is verified."));}
  }
}
if(!customElements.get("foxy-fm-panel"))customElements.define("foxy-fm-panel",FoxyFMPanel);
