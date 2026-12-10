"""Pure, bounded playback and metadata logic; no HA or network dependencies."""
from datetime import datetime, timezone
from html import unescape
from html.parser import HTMLParser
import re
import unicodedata
from urllib.parse import urlsplit, quote

FIELDS = ("song", "artist", "album", "playlist", "command")
LIMIT = 500

def clean(value, max_len=300):
    if not isinstance(value, str):
        return ""
    return unescape(value).strip().strip("\u200e\u200f\ufeff").strip()[:max_len]

def apple_url(value):
    if not isinstance(value, str) or len(value) > 2048 or any(ord(c)<32 or c.isspace() for c in value):
        raise ValueError("Share an Apple Music HTTPS URL.")
    p = urlsplit(value)
    if p.scheme != "https" or p.netloc.lower() != "music.apple.com" or p.fragment or not re.match(r"^/[a-z]{2}/(?:album|song|playlist|artist)/",p.path):
        raise ValueError("Only music.apple.com song, album, artist and playlist URLs are accepted.")
    return value

class PageTitle(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.in_title = False
        self.parts = []
    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self.in_title = True
    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
    def handle_data(self, data):
        if self.in_title and sum(map(len,self.parts)) < 2048:
            self.parts.append(data)

def parse_apple(html, url):
    page = PageTitle()
    page.feed(html)
    title = clean("".join(page.parts), 1000)
    title = re.sub(r"\s*[-–—]\s*Apple Music\s*$", "", title).strip()
    fields = dict.fromkeys(FIELDS, "")
    for kind in ("Song", "Album"):
        m = re.fullmatch(r"(.+?)\s*[-–—]\s*"+kind+r"\s+by\s+(.+)",title)
        if m:
            fields[kind.lower()],fields["artist"] = map(clean,m.groups())
            return fields
    path = urlsplit(apple_url(url)).path
    if "/playlist/" in path and title:
        fields["playlist"] = clean(re.split(r"\s*[-–—]\s*Playlist(?:\s|$)|\s+by\s+",title,maxsplit=1)[0])
    elif "/artist/" in path and title:
        fields["artist"] = clean(title)
    else:
        raise ValueError("Apple Music metadata could not be recognized; enter it manually.")
    if not any(fields.values()):
        raise ValueError("Apple Music returned no usable metadata.")
    return fields

def play_command(fields, provider, group="", *, group_wording="destination_first"):
    raw = clean(fields.get("command"),1000)
    if raw:
        return raw
    song,artist,album,playlist = (clean(fields.get(k)) for k in ("song","artist","album","playlist"))
    if playlist:
        command = f"Play the {playlist} playlist"
    elif song and artist:
        command = f"Play the song {song} by {artist}" + (f" from the album {album}" if album else "")
    elif album and artist:
        command = f"Play the album {album} by {artist}"
    elif artist and not (song or album):
        command = f"Play songs by {artist}"
    else:
        raise ValueError("Enter a playlist, artist, or a song/album with artist.")
    provider = clean(provider) or "Apple Music"
    if group:
        if group_wording == "provider_first":
            return f"{command} from {provider} on the {group} group"
        if artist and not (song or album or playlist):
            command = f"Play music from {artist}"
        return f"{command} on the {group} from {provider}"
    return f"{command} on {provider}"

def slug(value):
    value = unicodedata.normalize("NFKC",clean(value))
    value = re.sub(r"[’']", "", value)
    return quote(re.sub(r"[^\w]+","-",value).strip("-"),safe="-")

def lyric_links(title,artist):
    a,t = slug(artist),slug(title)
    return ("https://genius.com/"+a+"-"+t+"-lyrics",
            "https://www.google.com/search?q="+quote(clean(title)+" "+clean(artist)+" lyrics Musixmatch",safe=""))

def player_kind(platform, model, model_id, override=""):
    """Provider hardware metadata, never the entity's display name."""
    if platform != "alexa_media":
        return "other"
    if override in ("echo","group","other"):
        return override
    model = clean(model).casefold()
    if model_id == "A3C9PE6TNYLTCH" or "speaker group" in model or "multi-room" in model or "stereo pair" in model:
        return "group"
    # The platform exposes Alexa-enabled devices, not exclusively Echo speakers.
    if any(s in model for s in ("echo","wiim","sonos","alexa","polk","bose")) and not any(s in model for s in ("app","web","mobile","phone")):
        return "echo"
    return "other"

def stable_visibility(settings, identity, kind):
    return settings.get("visibility",{}).get(identity,kind=="group" or (kind=="echo" and settings.get("auto_show",True)))

def transport_service(action):
    return {"pause":"media_pause","resume":"media_play","stop":"media_stop","next":"media_next_track","previous":"media_previous_track"}[action]

def observed_group(eid, states, devices, manual):
    """Trust explicit membership or provider-reported group membership, not selected group."""
    state = states.get(eid)
    if not state:
        return eid
    members = state.attributes.get("group_members") or []
    for gid in dict.fromkeys([*members,*manual]):
        if gid not in devices or not devices[gid]["group"] or gid==eid:
            continue
        group = states.get(gid)
        if not group or group.state!="playing":
            continue
        if eid not in (manual.get(gid) or []) and eid not in (group.attributes.get("group_members") or []) and gid not in members:
            continue
        if all(clean(group.attributes.get(k)).casefold()==clean(state.attributes.get(k)).casefold() for k in ("media_title","media_artist")):
            return gid
    return eid


def timestamp(value):
    try:
        d = value if isinstance(value,datetime) else datetime.fromisoformat(value.replace("Z","+00:00"))
        return (d if d.tzinfo else d.replace(tzinfo=timezone.utc)).timestamp()
    except (AttributeError,TypeError,ValueError,OverflowError):
        return None

def track_key(row):
    return (clean(row.get("media_title")).casefold(),clean(row.get("artist")).casefold())

def add_history(history,row):
    """Deduplicate only same source (or confirmed group) and full track within 5s."""
    t = timestamp(row.get("timestamp"))
    if not row.get("media_title") or t is None:
        return False
    for old in history[:30]:
        old_t = timestamp(old.get("timestamp"))
        if old_t is not None and abs(t-old_t)<=5 and old.get("source_id")==row.get("source_id") and track_key(old)==track_key(row):
            return False
    history.insert(0,row)
    del history[LIMIT:]
    return True

def safe_art(value):
    value = clean(value,2048)
    try:
        p = urlsplit(value)
        return value if p.scheme == "https" and p.hostname and not p.username and not p.password else ""
    except ValueError:
        return ""

def import_history(rows):
    if not isinstance(rows,list) or len(rows)>5000:
        raise ValueError("Select a JSON array of at most 5,000 legacy records.")
    result=[]
    for item in rows:
        if not isinstance(item,dict):
            continue
        title,artist = clean(item.get("media_title")),clean(item.get("artist"))
        t=timestamp(item.get("timestamp"))
        if not title or t is None:
            continue
        try:
            iso=datetime.fromtimestamp(t,timezone.utc).isoformat()
        except (ValueError,OverflowError,OSError):
            continue
        echo=clean(item.get("echo_used")) or "Legacy Echo"
        g,m=lyric_links(title,artist)
        result.append(dict(media_title=title,artist=artist,echo_used=echo,source_id="legacy:"+echo,
                           timestamp=iso,entity_picture=safe_art(item.get("entity_picture")),lyrics_url=g,musixmatch_url=m))
    return sorted(result,key=lambda x:x["timestamp"],reverse=True)[:LIMIT]
