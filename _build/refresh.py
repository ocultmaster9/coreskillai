# -*- coding: utf-8 -*-
"""Re-derive ready markets, then rebuild hreflang, robots and the sitemap.
Run after any market changes state. One command so the three can never drift."""
import io, os, re, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import sync_ready
from tools import PAGES, path_for, url_for, ready_langs

# ── <lastmod> ────────────────────────────────────────────────────────────
# Google uses lastmod only when it is consistently accurate, so it is derived
# from the page's VISIBLE TEXT, never from file times: every build rewrites all
# 1,100+ pages (asset stamps, hreflang), which would make mtime-based dates lie.
# _build/data/lastmod.json keeps {url: {"h": text hash, "d": date or null}}.
# A changed hash gets today's date; a URL seen for the first time is new today.
# "d": null means the last change predates tracking (2026-12-13) and is unknown,
# so no lastmod is emitted for it rather than an invented one.
LASTMOD = os.path.join(HERE, 'data', 'lastmod.json')

def text_hash(path):
    import hashlib, html as _html
    h = io.open(path, encoding='utf-8').read()
    i = h.find('<body'); h = h[i:] if i >= 0 else h
    h = re.sub(r'<script\b.*?</script>|<style\b.*?</style>', ' ', h, flags=re.S | re.I)
    t = _html.unescape(re.sub(r'<[^>]+>', ' ', h))
    return hashlib.sha1(' '.join(t.split()).encode('utf-8')).hexdigest()[:16]

def file_for(url):
    rel = url.split('://', 1)[1].split('/', 1)[1] if url.count('/') > 2 else ''
    return os.path.join(rel, 'index.html') if rel else 'index.html'

def lastmod_for(url, state, today):
    f = file_for(url)
    if not os.path.isfile(f): return None
    h = text_hash(f); st = state.get(url)
    if st is None: state[url] = st = {'h': h, 'd': today}
    elif st['h'] != h: st['h'] = h; st['d'] = today
    return st['d']

def url_entry(url, prio, state, today):
    d = lastmod_for(url, state, today)
    lm = '\n    <lastmod>%s</lastmod>' % d if d else ''
    return '  <url>\n    <loc>%s</loc>%s\n    <changefreq>monthly</changefreq>\n    <priority>%s</priority>\n  </url>' % (url, lm, prio)


def main():
    done = sync_ready.sync()
    ready = sorted(ready_langs())
    langs = sorted({d for d in os.listdir('.') if os.path.isdir(d) and re.fullmatch(r'[a-z]{2}', d)} | {'en'})
    n = 0
    for lang in langs:
        for page in PAGES:
            f = path_for(lang, page)
            if not os.path.isfile(f): continue
            h = io.open(f, encoding='utf-8').read()
            block = "\n".join('<link rel="alternate" hreflang="%s" href="%s">' % (c, url_for(c, page)) for c in ready)
            block += '\n<link rel="alternate" hreflang="x-default" href="%s">' % url_for('en', page)
            new = re.sub(r'(?:\s*<link rel="alternate" hreflang="[^"]*" href="[^"]*">)+', '\n' + block, h, count=1)
            new = new.replace('<meta name="robots" content="noindex,follow">\n', '')
            if lang not in ready:
                new = new.replace('<link rel="canonical"',
                                  '<meta name="robots" content="noindex,follow">\n<link rel="canonical"', 1)
            if new != h:
                io.open(f, 'w', encoding='utf-8', newline='\n').write(new); n += 1
    import json, datetime
    today = datetime.date.today().isoformat()
    state = json.load(io.open(LASTMOD, encoding='utf-8')) if os.path.isfile(LASTMOD) else {}
    body = []
    for lg in ready:
        for pg in PAGES:
            f = path_for(lg, pg)
            if not os.path.isfile(f): continue
            body.append(url_entry(url_for(lg, pg), '1.0' if pg == 'home' else ('0.9' if pg.startswith('tests') else '0.5'), state, today))
    try:
        from guides_data import extra_urls
        for url, prio in extra_urls():
            body.append(url_entry(url, prio, state, today))
    except ImportError:
        pass
    io.open('sitemap.xml', 'w', encoding='utf-8', newline='\n').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(body) + '\n</urlset>\n')
    import xml.etree.ElementTree as ET; ET.parse('sitemap.xml')
    io.open(LASTMOD, 'w', encoding='utf-8', newline='\n').write(json.dumps(state, indent=0, sort_keys=True))
    stamp_assets()
    print('ready: %s | hreflang updated on %d pages | sitemap %d urls' % (' '.join(ready), n, len(body)))


def stamp_assets():
    """Append ?v=<content hash> to js/css URLs.

    Without this, a returning visitor keeps a cached js/i18n/<lang>.js while the
    HTML around it has moved on. That mismatch is what put raw key names like
    "card_min" on the live Arabic page. main.js no longer degrades when a key is
    missing, but stale strings should still arrive promptly rather than waiting
    for a browser cache to expire.
    """
    import hashlib, glob
    ver = {}
    for f in glob.glob('js/**/*.js', recursive=True) + glob.glob('css/*.css'):
        ver['/' + f.replace(os.sep, '/')] = hashlib.md5(
            io.open(f, 'rb').read()).hexdigest()[:8]
    n = 0
    for f in glob.glob('**/*.html', recursive=True):
        if f.startswith('_'):
            continue
        h = io.open(f, encoding='utf-8').read()
        def sub(m):
            url = m.group(2)
            v = ver.get(url.split('?')[0])
            return m.group(1) + (url.split('?')[0] + '?v=' + v if v else url) + m.group(3)
        new = re.sub(r'(\ssrc=")(/js/[^"]+)(")', sub, h)
        new = re.sub(r'(\shref=")(/css/[^"]+)(")', sub, new)
        if new != h:
            io.open(f, 'w', encoding='utf-8', newline='\n').write(new)
            n += 1
    print('  asset versions stamped on %d pages' % n)
    return n

if __name__ == '__main__':
    main()
