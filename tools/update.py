#!/usr/bin/env python3
"""AntTube: henter de nyeste YouTube-videoer til web-udgaven.

Kører hver nat som GitHub Action. Læser kanallisterne i yt-sources.json,
henter hver YouTube-kanals /videos-side og skriver:
  bake-web.json    – videolister pr. kanal-gruppe (indlæses af index.html)
  tidsmaskine.json – videoer pr. år (1970–2010) til Tidsmaskinen
  yt-cache.json    – mellemlager pr. YouTube-kanal (beholder gamle videoer hvis en side fejler)
Kun standardbiblioteket bruges.
"""
import json, re, time, sys, datetime, urllib.request, urllib.parse
LOG = {}

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
HDR = {'User-Agent': UA, 'Accept-Language': 'da-DK,da;q=0.9,en;q=0.8', 'Cookie': 'CONSENT=YES+cb; SOCS=CAI'}
EMOJI = re.compile('[\U0001F000-\U0001FFFF☀-➿️]')

def get(url, tries=2):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers=HDR)
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.read().decode('utf-8', 'replace')
        except Exception as e:
            if k == tries - 1:
                print('  fejl', url, e, file=sys.stderr)
            time.sleep(2)
    return ''

def parse(html):
    m = re.search(r'var ytInitialData = (\{.*?\});</script>', html, re.S)
    if not m:
        m = re.search(r'window\["ytInitialData"\]\s*=\s*(\{.*?\});\s*(?:window|</script>)', html, re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(1))
    except Exception:
        return None

def txt(o):
    if not o: return ''
    if isinstance(o, str): return o
    return o.get('simpleText') or o.get('content') or ''.join(r.get('text', '') for r in o.get('runs', []))

def secs(b):
    b = (b or '').strip()
    if not re.fullmatch(r'\d+(:\d+)+', b): return 0
    t = 0
    for p in b.split(':'): t = t * 60 + int(p)
    return t

def items(d, lim=40):
    out, seen = [], set()
    def walk(o):
        if len(out) >= lim: return
        if isinstance(o, list):
            for x in o: walk(x)
            return
        if not isinstance(o, dict): return
        if 'lockupViewModel' in o:
            v = o['lockupViewModel']
            s = json.dumps(v, ensure_ascii=False)
            if 'lockup' not in LOG: LOG['lockup'] = s[:2500]
            mm = re.search(r'"(?:text|content)": ?"(\d{1,2}(?::\d\d){1,2})"', s)
            if not mm:
                ma = re.search(r'(\d+) (?:hours?|timer?)[, ]+(\d+) (?:minutes?|minutter)|(\d+) (?:minutes?|minutter)', s)
                if ma:
                    h = int(ma.group(1)) if ma.group(1) else 0; m = int(ma.group(2) or ma.group(3) or 0)
                    mm = re.match(r'(.*)', '%d:%02d:00' % (h, m))
            ti = txt(((v.get('metadata') or {}).get('lockupMetadataViewModel') or {}).get('title'))
            cid = v.get('contentId')
            if cid and cid not in seen and not re.search(r'members only|kun for medlemmer', ti, re.I):
                seen.add(cid); out.append([cid, secs(mm.group(1) if mm else ''), ti])
            return
        if 'reelItemRenderer' in o or 'shortsLockupViewModel' in o:
            return
        if 'playlistVideoRenderer' in o:
            p = o['playlistVideoRenderer']
            vid = p.get('videoId')
            if vid and vid not in seen and p.get('isPlayable', True) is not False:
                seen.add(vid)
                try: L = int(p.get('lengthSeconds') or 0)
                except Exception: L = 0
                out.append([vid, L or secs(txt(p.get('lengthText'))), txt(p.get('title'))])
            return
        r = o.get('videoRenderer') or o.get('gridVideoRenderer') or o.get('compactVideoRenderer') or o.get('videoWithContextRenderer')
        if r and r.get('videoId'):
            vid = r['videoId']
            if vid not in seen:
                seen.add(vid)
                L = txt(r.get('lengthText'))
                if not L:
                    mm = re.search(r'"text": ?\{"(?:simpleText|runs)": ?(?:"([^"]+)"|\[\{"text": ?"([^"]+)")', json.dumps(r.get('thumbnailOverlays', [])))
                    L = (mm.group(1) or mm.group(2)) if mm else ''
                out.append([vid, secs(L), txt(r.get('title')) or txt(r.get('headline'))])
            return
        for x in o.values(): walk(x)
    walk(d)
    return out

def clean(t): return EMOJI.sub('', t).strip()

def main():
    src = json.load(open('yt-sources.json', encoding='utf-8'))
    try: cache = json.load(open('yt-cache.json', encoding='utf-8'))
    except Exception: cache = {}
    now = int(time.time())
    YTH, YTN, YTMIN, MUS = src['YTH'], src['YTN'], src['YTMIN'], set(src['YTMUS'])
    ok = fail = 0
    for k, handles in YTH.items():
        for h in handles:
            d = parse(get('https://www.youtube.com/' + h + '/videos'))
            if not d:
                fail += 1; continue
            mn = YTMIN.get(k) or (90 if h in MUS else 60)
            add = [x for x in items(d) if mn <= x[1] <= 10800][: 12 if k == 'fm' else 8]
            name = YTN.get(h) or urllib.parse.unquote(h[1:])
            add = [[x[0], x[1], clean(x[2])[:70] if h in MUS else name + ': ' + clean(x[2])[:70]] for x in add]
            if add:
                cache[h] = {'t': now, 'i': add}; ok += 1
            else:
                fail += 1
            time.sleep(0.8)
    for k, p in src.get('YTPL', {}).items():
        d = parse(get('https://www.youtube.com/playlist?hl=da&list=' + p['id']))
        if not d:
            fail += 1; continue
        L = [[x[0], x[1], clean(x[2])[:80]] for x in items(d, 200) if p.get('min', 0) <= x[1] <= 14400]
        if L:
            cache['PL:' + p['id']] = {'t': now, 'i': L}; ok += 1
        time.sleep(0.8)
    bake = {}
    for k, handles in YTH.items():
        L = []
        for h in handles:
            e = cache.get(h)
            if e and now - e['t'] < 21 * 86400: L.extend(e['i'])
        if L: bake[k] = L
    for k, p in src.get('YTPL', {}).items():
        e = cache.get('PL:' + p['id'])
        if e and now - e['t'] < 21 * 86400: bake[k] = e['i']
    print('kanaler ok', ok, 'fejl', fail)
    LOG['kanaler'] = {'ok': ok, 'fejl': fail}

    # Tidsmaskine: alle år om søndagen (eller hvis de mangler), ellers 6 af de ældste
    try: tm = json.load(open('tidsmaskine.json', encoding='utf-8'))
    except Exception: tm = {}
    meta = cache.get('_tm', {})
    years = list(range(1970, 2011))
    sunday = datetime.datetime.now(datetime.timezone.utc).weekday() == 6
    todo = [y for y in years if str(y) not in tm or sunday]
    if not todo:
        todo = sorted(years, key=lambda y: meta.get(str(y), 0))[:6]
    for y in todo:
        Q = ['dansk melodi grand prix %d' % y, 'danske reklamer %d' % y, 'dansk tv %d' % y, 'top hits %d music video' % y]
        out, seen = [], set()
        for q in Q:
            html = get('https://www.youtube.com/results?hl=da&gl=DK&search_query=' + urllib.parse.quote(q))
            d = parse(html)
            if 'search' not in LOG:
                mt = re.search(r'<title>(.*?)</title>', html or '', re.S)
                LOG['search'] = {'q': q, 'bytes': len(html or ''), 'title': (mt.group(1)[:80] if mt else ''), 'has_data': 'ytInitialData' in (html or ''), 'parsed': bool(d)}
                if d:
                    its = items(d, 30); LOG['search']['items'] = len(its); LOG['search']['sample'] = its[:3]
            if not d: continue
            n = 0
            for x in items(d, 30):
                if 60 <= x[1] <= 5400 and x[0] not in seen and n < 6:
                    seen.add(x[0]); out.append([x[0], x[1], clean(x[2])[:90]]); n += 1
            time.sleep(0.8)
        if out:
            tm[str(y)] = out; meta[str(y)] = now
    cache['_tm'] = meta
    print('tidsmaskine år', len(tm))
    LOG['tidsmaskine_aar'] = len(tm); LOG['tid'] = datetime.datetime.now(datetime.timezone.utc).isoformat()

    if bake:
        json.dump(bake, open('bake-web.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    if tm:
        json.dump(tm, open('tidsmaskine.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'), sort_keys=True)
    json.dump(cache, open('yt-cache.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    json.dump(LOG, open('update-log.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
