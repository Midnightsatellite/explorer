"""Reads the French channel's feed (@MidnightSatelliteFR) and writes shorts-fr.json for the French landing page
(/explorateur/). Only space Shorts: titles with #shorts, published from 1 December 2026 (when the channel became the
French Midnight Satellite; the older song Shorts are left out)."""
import json, re, urllib.request, xml.etree.ElementTree as ET, sys, datetime, pathlib
HANDLE, SINCE = 'MidnightSatelliteFR', '2026-12-01'
UA = {'User-Agent': 'Mozilla/5.0 space-shorts-bot', 'Accept-Language': 'en'}
idf = pathlib.Path('scripts/channel-id-fr.txt')
def get(url): return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read()
cid = idf.read_text().strip() if idf.exists() else ''
if not cid:
    try:
        page = get(f'https://www.youtube.com/@{HANDLE}').decode('utf-8', 'ignore')
        m = re.search(r'<link rel="canonical" href="https://www\.youtube\.com/channel/(UC[\w-]{22})"', page) or \
            re.search(r'"(?:externalId|channelId)":"(UC[\w-]{22})"', page)
        cid = m.group(1) if m else ''
        if cid: idf.write_text(cid + '\n')
    except Exception as e:
        print('channel page not reachable:', e)
if not cid: print('no channel id, keeping old list'); sys.exit(0)
NS = {'a': 'http://www.w3.org/2005/Atom', 'yt': 'http://www.youtube.com/xml/schemas/2015'}
try: root = ET.fromstring(get(f'https://www.youtube.com/feeds/videos.xml?channel_id={cid}'))
except Exception as e: print('feed not reachable, keeping old list:', e); sys.exit(0)
items = []
for en in root.findall('a:entry', NS):
    vid = en.findtext('yt:videoId', namespaces=NS); title = en.findtext('a:title', namespaces=NS) or ''
    pub = en.findtext('a:published', namespaces=NS) or ''
    if vid and '#shorts' in title.lower() and pub[:10] >= SINCE:
        items.append({'id': vid, 'title': ' '.join(w for w in title.split() if w.lower() != '#shorts').strip(), 'published': pub})
items.sort(key=lambda x: x['published'], reverse=True)
if not items: print('no French space Shorts found, keeping old list'); sys.exit(0)
try: old = json.load(open('shorts-fr.json'))
except Exception: old = {}
if old.get('items') == items[:12]: print('no change'); sys.exit(0)
json.dump({'updated': datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'), 'items': items[:12]}, open('shorts-fr.json', 'w'), ensure_ascii=False, indent=1)
print('updated', len(items))
