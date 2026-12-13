# -*- coding: utf-8 -*-
"""2026-12-11. Own-data report + fixes that follow from it (idempotent).

Data: Cloudflare D1 'coreskillai-responses', read-only queries run 2026-12-11.
IQ: 849 completed sessions (36 items); Mental Rotation: 260 (20 items).
KR-20 computed from per-position p and total-score variance; corrected item-total
correlations from AVG(correct*raw). Numbers are in _build/data/test_data_2026-12-11.json.

Changes:
 1. New EN page /test-data-report/ (guides system).
 2. js/tests/iq.js: SEM 5.8 (assumed alpha .85) -> 8.0 (measured KR-20 .72),
    so the 95% interval is about +/-16, not +/-11.
 3. IQ article in 43 languages (content + served page): SEM 6 -> 8, +/-11 -> +/-16,
    example 104-126 -> 99-131. EN sentence now says it was measured.
 4. EN guides: methodology (reliability paragraph, Big Five row, 'pattern' wrongly
    listed as sending data), are-online-iq-tests-accurate, iq-score-chart.
"""
import io, os, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(HERE, '..'))
def rd(p): return io.open(p, encoding='utf-8').read()
def wr(p, s): io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
D = json.load(io.open('_build/data/test_data_2026-12-11.json', encoding='utf-8'))

def rows(items):
    return '\n'.join('<tr><td>%d</td><td>%d%%</td><td>%.2f</td></tr>' % (i + 1, round(p * 100), rc)
                     for i, (p, r, rc) in enumerate(items))

IQ, RO = D['iq'], D['rotation']
PAGE = """<p>Most free online tests never publish anything about how well they work. This page reports what the anonymous answers collected by two of our tests show, including the parts that are not flattering. It covers the <a href="/tests/iq/">IQ test</a> (%(iqN)s completed attempts, 30 August to 11 December 2026) and the <a href="/tests/rotation/">mental rotation test</a> (%(roN)s completed attempts, 6 September to 11 December 2026).</p>

<h2>What was collected</h2>
<p>When someone finishes one of these two tests, the page sends which puzzle appeared at each position, whether it was answered correctly, how long it took, the total score, the language of the page and the date. No name, email, IP address, cookie or device identifier is stored. Because of that, one person who took the test twice counts twice, and we know nothing about age, education or country beyond the page language. The <a href="/privacy/">privacy policy</a> describes the collection.</p>

<h2>Reliability: how consistent the scores are</h2>
<p>Reliability says how much of the spread in scores reflects real differences between people rather than chance. For tests scored right or wrong, a standard estimate is KR-20 (Kuder and Richardson, 1937), which runs from 0 to 1. Values around 0.70 are usually seen as acceptable for research on groups, and values of 0.90 or more are expected before a test is used to make decisions about individuals (Nunnally and Bernstein, 1994).</p>
<div class="table-wrap"><table>
<thead><tr><th>Test</th><th>Completed attempts</th><th>Items</th><th>Mean raw score</th><th>SD</th><th>KR-20</th></tr></thead>
<tbody>
<tr><td>IQ (matrix reasoning)</td><td>%(iqN)s</td><td>36</td><td>%(iqM)s</td><td>%(iqSD)s</td><td>%(iqK)s</td></tr>
<tr><td>Mental rotation</td><td>%(roN)s</td><td>20</td><td>%(roM)s</td><td>%(roSD)s</td><td>%(roK)s</td></tr>
</tbody></table></div>
<p><strong>IQ test: %(iqK)s.</strong> Until now the result page assumed a reliability of 0.85, the typical value for matrix tests of this length, and drew a 95%% confidence interval of about ±11 points from it. Our own data give a lower figure. On the IQ scale (SD 15), a reliability of %(iqK)s means a standard error of measurement of about 8 points, so the honest 95%% interval is about <strong>±16 points</strong>. The result page now uses the measured value.</p>
<p><strong>Mental rotation: %(roK)s.</strong> This is high, but it comes partly from a ceiling: %(roCeil)s of the %(roN)s attempts scored 20 out of 20, so the test does not separate the strongest performers. Harder items are needed at the top.</p>

<h2>Item difficulty and discrimination: IQ test</h2>
<p>Each attempt generates fresh puzzles, so the table reports positions, not fixed questions. Position 1 is the easiest rule combination and difficulty rises with position. "Correct" is the share of attempts that got that position right. With six options, chance alone gives about 17%%. "Discrimination" is the corrected item-total correlation: how strongly getting that position right goes with a high score on the rest of the test. Values below about 0.20 mean the position adds little information.</p>
<div class="table-wrap"><table>
<thead><tr><th>Position</th><th>Correct</th><th>Discrimination</th></tr></thead>
<tbody>
%(iqRows)s
</tbody></table></div>
<p>Two things stand out. Difficulty rises in the intended order, from 71%% correct at position 1 to 18%% at position 36, which supports the rule-count design. But from about position 29 onwards the success rate is close to chance and discrimination falls to 0.05–0.18. Those last positions are mostly being guessed, either because the puzzles are too hard or because time runs out. That lowers reliability, so we changed it. Since 11 December 2026 the test no longer uses rule combinations harder than the level where success was still about 30%% and discrimination about 0.2 (a difficulty weight of 7 in our generator, positions up to about 25 in the table above). The last positions are now spread across that calibrated range instead. Each attempt records the difficulty of every item, so we can compare attempts before and after the change and will report the new figures here once enough have come in.</p>

<h2>Correction, 13 December 2026: a defect in the IQ puzzles</h2>
<p>While auditing the puzzle generator we found a defect that affects the IQ figures above. Some shapes look the same after turning: a circle at any angle, and a square, diamond or cross turned by 90 degrees. The generator compared answer options by their stored values instead of by how they are drawn, so in about one item in five one of the wrong options looked exactly like the correct answer. On those items a visitor who chose the right picture could still be scored wrong. Every IQ figure on this page was measured before the fix, so the reliability, the share correct and the discrimination values are probably lower than the corrected test will show. The pattern recognition test uses the same generator and had the same defect.</p>
<p>Since 13 December 2026 every option is compared by its drawn appearance, a puzzle whose rule depends on a turn nobody can see is discarded, and no item can show two identical options. An automated check over 72,000 generated items finds no such case. Attempts are stored with their date, so figures from before and after the fix can be separated. Until new figures are published here, the IQ result keeps the measured reliability of 0.72 for its 95%% interval.</p>

<h2>Item difficulty and discrimination: mental rotation</h2>
<div class="table-wrap"><table>
<thead><tr><th>Position</th><th>Correct</th><th>Discrimination</th></tr></thead>
<tbody>
%(roRows)s
</tbody></table></div>
<p>Every position discriminates well (0.52–0.76), and difficulty rises with rotation angle as expected, from 79%% correct to 61%%. The weak point is the ceiling noted above.</p>

<h2>Limits of these figures</h2>
<ul>
<li>The sample is whoever chose to finish a test on this site. It is not representative of any population, so these numbers say how the tests behave, not what is normal for people in general.</li>
<li>Repeat attempts by the same person cannot be removed, because nothing identifies a person.</li>
<li>Attempts in 43 languages are pooled. Checking whether items work the same way across languages needs more data per language than most markets have so far.</li>
<li>KR-20 assumes the positions measure one ability. It is an estimate with its own uncertainty, which shrinks as more attempts come in.</li>
</ul>
<p>We will update this page as the data grow. The method behind every test is on the <a href="/methodology/">methodology page</a>.</p>

<h2>Sources</h2>
<ul class="sources">
<li>Kuder, G. F., &amp; Richardson, M. W. (1937). The theory of the estimation of test reliability. <em>Psychometrika, 2</em>(3), 151–160.</li>
<li>Nunnally, J. C., &amp; Bernstein, I. H. (1994). <em>Psychometric theory</em> (3rd ed.). McGraw-Hill.</li>
<li>Raven, J. (2000). The Raven's Progressive Matrices: Change and stability over culture and time. <em>Cognitive Psychology, 41</em>(1), 1–48.</li>
<li>Shepard, R. N., &amp; Metzler, J. (1971). Mental rotation of three-dimensional objects. <em>Science, 171</em>(3972), 701–703.</li>
</ul>
""" % dict(iqN='{:,}'.format(IQ['N']), roN='{:,}'.format(RO['N']), iqM=IQ['mean'], iqSD=IQ['sd'], iqK='%.2f' % IQ['kr20'],
           roM=RO['mean'], roSD=RO['sd'], roK='%.2f' % RO['kr20'], roCeil=D['rotation_ceiling'],
           iqRows=rows(IQ['items']), roRows=rows(RO['items']))

ENTRY = """ dict(slug='test-data-report', kind='ref', min=8, tests=['iq', 'rotation'], ref=['methodology', 'are-online-iq-tests-accurate'], published='2026-12-11', published_human='December 11, 2026',
      title='Our Own Test Data: Reliability and Item Difficulty for the IQ and Mental Rotation Tests',
      desc='What 1,109 anonymous completed attempts show about how consistent our IQ and mental rotation tests are, which items work, which do not, and what we changed.'),
"""

def guide_page():
    wr('_build/content/guides/test-data-report.html', PAGE)
    g = rd('_build/guides_data.py')
    if "slug='test-data-report'" not in g:
        g = g.replace(" # ---- standalone ----", ENTRY + " # ---- standalone ----", 1)
        g = g.replace("ref=['iq-score-chart', 'digit-span-norms', 'reaction-time-by-age', 'average-typing-speed', 'big-five-score-meaning', 'adult-adhd-test']",
                      "ref=['iq-score-chart', 'digit-span-norms', 'reaction-time-by-age', 'average-typing-speed', 'big-five-score-meaning', 'adult-adhd-test', 'test-data-report']", 1)
        wr('_build/guides_data.py', g)

def iq_js():
    f = 'js/tests/iq.js'; s = rd(f)
    old = """// Standard error of measurement: SEM = SD * sqrt(1 - reliability).
// Matrix tests of this length typically land near alpha = .85, which gives
// SEM ≈ 15 * sqrt(.15) ≈ 5.8, so a 95% interval is roughly ±11 points. Showing
// that band is the single biggest honesty difference between this test and the
// competition, all of whom report a bare number they cannot justify.
const SEM = 5.8;"""
    new = """// Standard error of measurement: SEM = SD * sqrt(1 - reliability).
// Reliability is MEASURED on our own data: KR-20 = .72 from 849 completed
// attempts (D1 coreskillai-responses, 2026-12-11; see /test-data-report/).
// SEM = 15 * sqrt(.28) ≈ 8.0, so the 95% interval is about ±16 points.
// (It used to assume .85 / SEM 5.8 / ±11, which was too narrow.)
const SEM = 8.0;"""
    if new not in s:
        assert old in s; wr(f, s.replace(old, new, 1))

NUM6 = re.compile(r'(?<![\d.,])(6|۶)(?![\d.,%])')
def fix_iq_article(path, lang):
    s = rd(path); o = s
    en_old = "For a matrix test of this length, the standard error of measurement is about 6 IQ points, so your result comes with a 95% confidence interval of roughly ±11 points."
    en_new = "Measured on our own data from 849 completed attempts, the standard error of measurement is about 8 IQ points, so your result comes with a 95% confidence interval of roughly ±16 points (<a href=\"/test-data-report/\">see the data</a>)."
    if lang == 'en':
        if en_new not in s:
            assert s.count(en_old) == 1, path; s = s.replace(en_old, en_new, 1)
    else:
        m = re.search(r'<p>(?:(?!</p>).)*?±\s?(11|۱۱)(?:(?!</p>).)*?</p>', s, re.S)
        if m:
            para = m.group(0)
            i = re.search(r'±\s?(11|۱۱)', para).start()
            head, tail = para[:i], para[i:]
            # SEM figure: the last standalone 6 before the ± sign
            hits = list(NUM6.finditer(head))
            assert hits, path
            h = hits[-1]; head = head[:h.start()] + ('8' if h.group(1) == '6' else '۸') + head[h.end():]
            tail = re.sub(r'±(\s?)11', r'±\g<1>16', tail, count=1); tail = re.sub(r'±(\s?)۱۱', r'±\g<1>۱۶', tail, count=1)
            new = (head + tail).replace('104–126', '99–131').replace('104-126', '99-131').replace('۱۰۴–۱۲۶', '۹۹–۱۳۱')
            s = s.replace(para, new, 1)
        else:
            assert '±16' in s or '± 16' in s or '±۱۶' in s, path
    if s != o: wr(path, s)

def guides_en():
    f = '_build/content/guides/methodology.html'; s = rd(f); o = s
    s = s.replace("For the IQ test we assume a reliability of 0.85 (typical for matrix tests of this length), which gives a standard error of measurement of 15 × √(1 − 0.85) ≈ 5.8 points and a 95% interval of about ±11. This reliability is an assumption until we can estimate it from data.",
                  "For the IQ test, reliability is now measured from our own anonymous data: KR-20 = 0.72 from 849 completed attempts, which gives a standard error of measurement of 15 × √(1 − 0.72) ≈ 8 points and a 95% interval of about ±16. The mental rotation test measures 0.94. The details, including the items that do not work well yet, are in our <a href=\"/test-data-report/\">test data report</a>.")
    s = s.replace("The IQ, pattern recognition and mental rotation tests can also send", "The IQ and mental rotation tests can also send")
    s = s.replace("<td>Raw 10–50 per trait, shown out of 100</td><td>No. Not a percentile</td>",
                  "<td>Raw 10–50 per trait, shown out of 100, plus a percentile</td><td>Compared with 603,322 online respondents to the same items (Open-Source Psychometrics Project); volunteers, not a representative sample</td>")
    if s != o: wr(f, s)
    f = '_build/content/guides/are-online-iq-tests-accurate.html'; s = rd(f); o = s
    s = s.replace("A 95% confidence interval is then roughly ±11 points. So someone who gets \"115\" should read it as \"most likely between about 104 and 126\".",
                  "A 95% confidence interval is then roughly ±11 points. Our own IQ test turned out less reliable than that when we measured it: 0.72 from 849 attempts, which means about ±16 points (<a href=\"/test-data-report/\">see the data</a>). So someone who gets \"115\" on it should read it as \"most likely between about 99 and 131\".")
    if s != o: wr(f, s)
    f = '_build/content/guides/iq-score-chart.html'; s = rd(f); o = s
    s = s.replace("shown with a 95% confidence interval of about ±11 points", "shown with a 95% confidence interval of about ±16 points, based on its measured reliability")
    if s != o: wr(f, s)

if __name__ == '__main__':
    guide_page(); iq_js(); guides_en()
    langs = sorted(d for d in os.listdir('_build/content') if re.fullmatch(r'[a-z]{2}', d))
    for l in langs:
        fix_iq_article('_build/content/%s/iq.html' % l, l)
        fix_iq_article('tests/iq/index.html' if l == 'en' else '%s/tests/iq/index.html' % l, l)
    print('ok', len(langs))
