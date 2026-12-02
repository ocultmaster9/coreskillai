# -*- coding: utf-8 -*-
"""Completeness audit. A market is DONE only when every column passes.
Run from the site root. Exits non-zero if any ready market is incomplete."""
import io, os, re, sys, glob, unicodedata

PAGES = ['home','about','privacy','terms','contact','tests',
         'tests/iq','tests/reaction-time','tests/memory','tests/pattern',
         'tests/color-vision','tests/big-five','tests/eq','tests/focus','tests/typing',
         'tests/rotation','tests/career','tests/hearing','tests/vision','tests/cps','tests/personality-type','tests/love-language','tests/attachment-style','tests/astigmatism','tests/anxiety','tests/depression']
TESTS = ['iq','reaction-time','memory','pattern','color-vision','big-five','eq','focus','typing','rotation','career','hearing','vision','cps','personality-type','love-language','attachment-style','astigmatism','anxiety','depression']
SCRIPT_OF = {'ru':'CYRILLIC','uk':'CYRILLIC','bg':'CYRILLIC','sr':'CYRILLIC','mk':'CYRILLIC',
             'el':'GREEK','he':'HEBREW','ar':'ARABIC','fa':'ARABIC','hi':'DEVANAGARI','th':'THAI',
             'ja':'CJK','zh':'CJK','ko':'HANGUL'}

def parse_block(b):
    out={}; i=0; n=len(b)
    while i<n:
        if b[i]=='"':
            i+=1
            while i<n and b[i]!='"': i+= 2 if b[i]=='\\' else 1
            i+=1; continue
        m=re.match(r'([A-Za-z_]\w*)\s*:\s*"',b[i:])
        if m:
            j=i+m.end(); v=''
            while j<n and b[j]!='"':
                v+=b[j]; j+= 2 if b[j]=='\\' else 1
            out[m.group(1)]=v; i=j+1; continue
        i+=1
    return out

def strings(lang):
    p='js/i18n/%s.js'%lang
    if not os.path.isfile(p): return {}
    s=io.open(p,encoding='utf-8').read()
    m=re.search(r'window\.TRANSLATIONS\.%s = \{\n(.*?)\n\};'%lang,s,re.S)
    return parse_block(m.group(1)) if m else {}

def path_for(lang,page):
    sub='' if page=='home' else page
    base='' if lang=='en' else lang
    parts=[x for x in (base,sub) if x]
    return os.path.join(*parts,'index.html') if parts else 'index.html'

def body_text(h):
    b=re.search(r'<body.*?</body>',h,re.S)
    if not b: return ''
    t=re.sub(r'<script.*?</script>|<style.*?</style>','',b.group(0),flags=re.S)
    return re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',t)).strip()

def ready():
    s=io.open('js/languages.js',encoding='utf-8').read()
    return [m.group(1) for m in re.finditer(r'  ([a-z]{2}): \{[^}]*ready: true',s)]

def registry():
    s=io.open('js/languages.js',encoding='utf-8').read()
    return [m.group(1) for m in re.finditer(r'  ([a-z]{2}): \{ name:',s)]

def in_flight():
    """Every market with work started - a strings file on disk. Reporting only
    `ready` ones would say "3 of 3 complete" and hide all remaining work."""
    return sorted({os.path.basename(f)[:-3] for f in glob.glob('js/i18n/*.js')})

def passages(lang):
    s=io.open('js/tests/typing.js',encoding='utf-8').read()
    b=re.search(r'const PASSAGES=\{(.*?)\n\};',s,re.S).group(1)
    m=re.search(r'\n  %s:\[(.*?)\n  \]'%lang,b,re.S)
    return len(re.findall(r'"',m.group(1)))//2 if m else 0

def _obj_body(s, name):
    """Body of `name = { ... }`, located by BRACE MATCHING.

    The old version used a lazy regex up to the next '\n};'. When ITEMS_I18N
    was an empty `{}` on one line that regex sailed straight past it and
    captured the rest of the file, so it found the language banks that had
    been mis-filed inside TRAIT_INFO/BRANCHES and happily reported a full
    50/28 for every market. Every non-English Big Five and EQ test was
    serving ENGLISH statements while this audit called all 34 markets
    complete. Match braces; never trust a lazy scan to find an object end.
    """
    i = s.find(name)
    if i < 0: return ''
    b = s.find('{', i)
    if b < 0: return ''
    depth = 0; j = b; instr = None; n = len(s)
    while j < n:
        c = s[j]
        if instr:
            if c == '\\': j += 2; continue
            if c == instr: instr = None
        elif c in '"\'`': instr = c
        elif c in '{[': depth += 1
        elif c in '}]':
            depth -= 1
            if depth == 0: return s[b+1:j]
        j += 1
    return ''


def items(fname, lang):
    """How many statements exist for this language in the ITEMS_I18N bank."""
    s=io.open('js/tests/%s.js'%fname,encoding='utf-8').read()
    body=_obj_body(s, 'ITEMS_I18N')
    if not body.strip(): return 0
    b=re.search(r'\n?\s*%s:\s*\[(.*?)\n?\s*\]'%lang, body, re.S)
    return len(re.findall(r'"', b.group(1)))//2 if b else 0

def stroop(lang):
    s=io.open('js/tests/focus.js',encoding='utf-8').read()
    b=re.search(r'const WORDS=\{(.*?)\n\};', s, re.S).group(1)
    return len(re.findall(r'%s:\s*[\'"]'%lang, b))




def _body_matches_en(lang, pg, h):
    """True when this page still carries verbatim English prose in its body.

    Delegates to check_untranslated.offenders rather than comparing whole-page
    text: nav and footer are already localised, so a naive whole-page diff said
    "different" even when the entire article body was English.
    """
    try:
        import importlib.util, os as _os
        _d = _os.path.dirname(_os.path.abspath(__file__))
        spec = importlib.util.spec_from_file_location(
            'cu', _os.path.join(_d, 'check_untranslated.py'))
        cu = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cu)
        return len(cu.offenders(path_for(lang, pg), path_for('en', pg))) > 0
    except Exception:
        return True          # cannot tell -> keep the old strict behaviour

def han_share(texts):
    """Fraction of letters that are Han ideographs.

    Needed because character counts are only comparable between scripts of
    similar information density. A Han glyph carries roughly a whole morpheme,
    so correct Chinese renders the same content in about 40% of the characters
    English needs - denser even than Japanese, which mixes phonetic kana in and
    lands near 75%. Measured from the text itself, so any ideographic language
    added later is handled without a per-language constant.
    """
    letters = han = 0
    for t in texts:
        for c in t:
            if c.isalpha():
                letters += 1
                if '\u4e00' <= c <= '\u9fff': han += 1
    return han / float(letters) if letters else 0.0


def density(lang):
    """This language's natural character expansion against English.

    Measured on the shared UI strings in js/i18n/<lang>.js, which are a faithful
    translation of the same English source in every market. That makes the number
    a property of the WRITING SYSTEM alone: unlike a median over page lengths it
    cannot be moved by how much or how little a given page happens to say, which
    is precisely the confound that broke every previous version of this check.
    Returns 0.0 when the strings file is missing or too sparse to trust.
    """
    EN = strings('en')
    S = strings(lang) if lang else {}
    keys = [k for k in EN if k in S and S[k].strip() and EN[k].strip()]
    if len(keys) < 20:
        return 0.0
    en = float(sum(len(EN[k]) for k in keys))
    return (sum(len(S[k]) for k in keys) / en) if en else 0.0


def thin_count(ratios, texts=(), lang=None):
    """Flag pages that are short FOR THIS LANGUAGE.

    Comparing raw character counts against English is invalid across scripts.
    Japanese renders the same content in ~73% of the characters English needs,
    so a flat "80% of English" rule marked all nine Japanese test pages thin
    while they were in fact complete. This is the same mistake that once
    flagged Finnish - fixed then by switching words to characters - but
    characters are just as script-dependent as words.

    The next fix took this language's own MEDIAN page length as its natural
    density. That fails whenever a market's pages are not uniformly rich, and
    18 markets are exactly that shape: ar bg cs el et fa he hi hr hu ja lt lv
    mk sk sl sr uk carry a longer, market-specific science section on eight of
    the nine test pages - the Bulgarian typing page discusses BDS versus
    phonetic Cyrillic layouts, content English does not have at all. Those
    eight pull the median up to 1.52x English, so the cutoff lands at 1.22x and
    every REMAINING page is flagged thin while carrying MORE text than the
    English original it is measured against. All 18 markets were held out of
    the sitemap and the language selector on that reading. Structurally the
    flagged pages are identical to English - same paragraphs, headings, list
    items and data-i18n nodes - so nothing was missing.

    A baseline drawn from page lengths cannot tell "eight pages too short" from
    "eight pages unusually long". So the baseline no longer comes from the
    pages: density() reads it off the shared UI strings, which say the same
    thing in every market. Empirically it tracks the shortest real page in each
    of the 43 markets closely (ja 0.45 vs 0.47, zh 0.33 vs 0.34, he 0.80 vs
    0.78, tl 1.23 vs 1.21), so 80% of it leaves room for honest variation while
    still catching a page that has lost a section or reverted to English.

    The old median rule stays as the fallback for a market whose strings file
    is missing or too sparse to measure.
    """
    if not ratios:
        return 0
    d = density(lang)
    if d:
        return sum(1 for _, r in ratios if r < d * 0.80)
    vals = sorted(r for _, r in ratios)
    med = vals[len(vals) // 2]
    # The absolute floor catches a language that is under-written everywhere.
    # It was calibrated on alphabetic and kana scripts; Chinese legitimately
    # sits near 0.40 and every one of its 15 pages was flagged thin while the
    # market was in fact complete - the same false positive this function was
    # written to fix for Japanese and Finnish, one script further along.
    floor = 0.28 if han_share(texts) > 0.5 else 0.45
    if med < floor:                # every page short => genuinely thin, not dense
        return len(ratios)
    return sum(1 for _, r in ratios if r < med * 0.80)


def audit():
    EN=strings('en'); nkeys=len(EN)
    en_titles=set()
    EN_LEN={}
    for pg in PAGES:
        f=path_for('en',pg)
        if os.path.isfile(f):
            EN_LEN[pg]=len(body_text(io.open(f,encoding='utf-8').read()))
    EN_SCI=set()
    for slug in TESTS:
        f=path_for('en','tests/'+slug)
        if os.path.isfile(f):
            ms=re.search(r'<section style="max-width:860px[^"]*">(.*?)</section>',
                         io.open(f,encoding='utf-8').read(),re.S)
            if ms:
                EN_SCI.add(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',ms.group(1))).strip()[:120])
    for pg in PAGES:
        f=path_for('en',pg)
        if os.path.isfile(f):
            mt=re.search(r'<title>(.*?)</title>',io.open(f,encoding='utf-8').read(),re.S)
            if mt: en_titles.add(mt.group(1).strip())
    rows=[]
    for lang in in_flight():
        T=strings(lang)
        keys_ok = len(T)==nkeys and not (set(EN)-set(T))
        pages_ok = sum(1 for pg in PAGES if os.path.isfile(path_for(lang,pg)))
        eng_title=0; sci_missing=0; sci_english=0; thin=0; ratios=[]; page_texts=[]
        for pg in PAGES:
            f=path_for(lang,pg)
            if not os.path.isfile(f): continue
            h=io.open(f,encoding='utf-8').read()
            mt=re.search(r'<title>(.*?)</title>',h,re.S)
            # An identical title is only an English LEAK if the body is English
            # too. "Contact | CoreSkillAI" is the correct French and Dutch title -
            # the word is the same in all three languages. The bug this guards
            # against (13-14 of 15 pages shipping the English title) always came
            # with an English body, so requiring both keeps the guard intact.
            if lang!='en' and mt and mt.group(1).strip() in en_titles:
                if _body_matches_en(lang, pg, h): eng_title+=1
            if pg.startswith('tests/'):
                ms=re.search(r'<section style="max-width:860px[^"]*">(.*?)</section>',h,re.S)
                if not ms: sci_missing+=1
                else:
                    # Compare against the ACTUAL English text, not a word-prefix regex.
                    # "Emotionale Intelligenz messen" matched /Emotional/ and produced a
                    # false positive on a correctly translated German page.
                    txt=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',ms.group(1))).strip()
                    if lang!='en' and txt[:120] in EN_SCI:
                        sci_english+=1
                # Thin-ness must be measured against the ENGLISH equivalent, in
                # CHARACTERS. A word-count threshold is English-calibrated and
                # wrong for agglutinative languages: the Finnish IQ page carries
                # 263 words but 2,191 characters against English's 336 words /
                # 2,179 characters - MORE text, 22% fewer words. Characters are
                # comparable across alphabetic scripts; words are not.
                en_chars = EN_LEN.get(pg, 0)
                if en_chars:
                    bt = body_text(h)
                    page_texts.append(bt)
                    ratios.append((pg, len(bt) / float(en_chars)))
        rows.append(dict(lang=lang, keys=len(T), keys_ok=keys_ok, pages=pages_ok,
                         eng_title=eng_title, sci_missing=sci_missing, sci_english=sci_english,
                         thin=thin_count(ratios, page_texts, lang), passages=passages(lang),
                         stroop=stroop(lang), b5=items('big-five',lang), eq=items('eq',lang)))
    return rows, nkeys

if __name__=='__main__':
    rows, nkeys = audit()
    print('%-4s %-8s %-6s %-8s %-8s %-8s %-5s %-6s %-7s %-6s %s' %
          ('lang','keys','pages','enTitle','sciMiss','sciEng','thin','pass/8','stroop/5','b5/50','eq/28'))
    bad=0
    for r in rows:
        ok = (r['keys_ok'] and r['pages']==len(PAGES) and r['eng_title']==0
              and r['sci_missing']==0 and r['sci_english']==0 and r['thin']==0
              and r['passages']>=8 and r['stroop']==5
              and (r['b5']==50 or r['lang']=='en') and (r['eq']==28 or r['lang']=='en'))
        flag = '' if ok else '  <-- INCOMPLETE'
        if flag: bad+=1
        print('%-4s %-8s %-6s %-8s %-8s %-8s %-5s %-6s %-8s %-6s %-6s%s' %
              (r['lang'], r['keys'], r['pages'], r['eng_title'], r['sci_missing'],
               r['sci_english'], r['thin'], r['passages'], r['stroop'], r['b5'], r['eq'], flag))
    done=len(rows)-bad
    print('\n%d complete | %d in progress | %d of %d markets in the registry not started'
          % (done, len(rows)-done, len(registry())-len(rows), len(registry())))
    print('OVERALL: %d of %d markets done (%.0f%%)' % (done, len(registry()), 100*done/len(registry())))
    sys.exit(1 if bad else 0)
