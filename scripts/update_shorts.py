"""Reads the public 'Space Shorts' YouTube playlist feed and writes shorts.json for the website."""
import json, urllib.request, xml.etree.ElementTree as ET, sys, datetime
PLAYLIST_ID = open('scripts/playlist-id.txt').read().strip()
URL = f'https://www.youtube.com/feeds/videos.xml?playlist_id={PLAYLIST_ID}'
NS = {'a': 'http://www.w3.org/2005/Atom', 'yt': 'http://www.youtube.com/xml/schemas/2015', 'media': 'http://search.yahoo.com/mrss/'}
try:
    req = urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0 space-shorts-bot'})
    root = ET.fromstring(urllib.request.urlopen(req, timeout=30).read())
except Exception as e:
    print('feed not reachable, keeping old list:', e); sys.exit(0)
items = []
for en in root.findall('a:entry', NS):
    vid = en.findtext('yt:videoId', namespaces=NS); title = en.findtext('a:title', namespaces=NS) or ''
    pub = en.findtext('a:published', namespaces=NS) or ''
    # only Shorts: their titles carry #shorts (long videos in the playlist are skipped)
    if vid and '#shorts' in title.lower():
        clean = ' '.join(w for w in title.split() if w.lower() != '#shorts').strip()
        items.append({'id': vid, 'title': clean, 'published': pub})
items.sort(key=lambda x: x['published'], reverse=True)
if not items:
    print('playlist empty, keeping old list'); sys.exit(0)
try: old = json.load(open('shorts.json'))
except Exception: old = {}
if old.get('items') == items[:12]: print('no change'); sys.exit(0)
json.dump({'updated': datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'), 'items': items[:12]}, open('shorts.json', 'w'), ensure_ascii=False, indent=1)
print('updated', len(items))
