"""Build canvas/home.html for COP 4610 from index.html (inline styles, no scripts,
absolute links), so the Canvas front page matches the course website.
Usage: python canvas/build_home.py   (run from the repo root after editing index.html)"""
import re
import sys
from bs4 import BeautifulSoup, Comment

repo = sys.argv[1].rstrip('/') if len(sys.argv) > 1 else '.'
BASE = 'https://xinliulab.github.io/FSU-COP4610-Operating-Systems/'
GARNET, GOLD = '#782f40', '#ceb888'
CELL = 'border: 1px solid #d1d5db; padding: 6px 8px; vertical-align: top'
H2 = f'font-size: 22px; margin: 28px 0 10px; padding: 8px 0; border-bottom: 2px solid {GOLD}; color: {GARNET};'
H3 = 'font-size: 18px; margin: 20px 0 8px; color: #4b5563;'
H4 = f'font-size: 16px; margin: 14px 0 6px; color: {GARNET};'
TABLE = 'width: 100%; border-collapse: collapse; margin: 12px 0 22px; font-size: 14px; border: 1px solid #d1d5db;'

soup = BeautifulSoup(open(f'{repo}/index.html', encoding='utf-8').read(), 'html.parser')
kicker = soup.select_one('.banner .kicker').get_text(' ', strip=True)
title = soup.select_one('.banner h1').get_text(' ', strip=True)
main = soup.find('main')

for t in main.find_all(['svg', 'script', 'style', 'button', 'dialog', 'img']):
    t.decompose()
for c in main.find_all(string=lambda s: isinstance(s, Comment)):
    c.extract()
for t in main.select('.wkm'):          # "Week N" label repeated inside each date cell
    t.decompose()

def absolute(u):
    if not u or re.match(r'(https?:|mailto:|#)', u):
        return u
    return BASE + re.sub(r'^\./', '', u)

for a in main.find_all('a'):
    if a.get('onclick', '').startswith('openVideo'):
        m = re.search(r"openVideo\('([^']+)'", a['onclick'])
        a['href'] = m.group(1) if m else a.get('href')
    a['href'] = absolute(a.get('href'))
    if a['href'] and a['href'].startswith('#'):
        a.unwrap()
        continue
    a.attrs = {k: v for k, v in a.attrs.items() if k == 'href'}
    a['target'] = '_blank'
    a['rel'] = 'noopener'

# facts list -> plain lines
for dl in main.select('dl.facts'):
    div = soup.new_tag('div')
    for dt in dl.find_all('dt'):
        dd = dt.find_next_sibling('dd')
        p = soup.new_tag('p', style='margin: 4px 0;')
        b = soup.new_tag('strong'); b.string = dt.get_text(' ', strip=True) + ' '
        p.append(b)
        small = dd.find('small')
        if small:
            small.insert_before(' ('); small.insert_after(')'); small.unwrap()
        for ch in list(dd.contents):
            p.append(ch)
        div.append(p)
    dl.replace_with(div)

# project cards -> list
for projs in main.select('div.projs'):
    ul = soup.new_tag('ul')
    for card in projs.select('.proj'):
        li = soup.new_tag('li')
        b = soup.new_tag('strong')
        b.string = f"{card.select_one('.id').get_text(strip=True)}: {card.select_one('.nm').get_text(strip=True)}"
        li.append(b)
        li.append(f" ({card.select_one('.dt').get_text(strip=True)})")
        ul.append(li)
    projs.replace_with(ul)

# policies: details/summary -> heading + body
for d in main.find_all('details'):
    s = d.find('summary')
    h = soup.new_tag('h4'); h.string = s.get_text(' ', strip=True)
    s.replace_with(h)
    d.name = 'div'

# schedule: part rows, line breaks between spans
for td in main.select('table.sched td'):
    for sp in td.find_all('span', recursive=False):
        cls = sp.get('class', [])
        if 'tp' in cls:
            sp['style'] = 'color: #6b7280; font-size: 13px;'
        sp.insert_after(soup.new_tag('br'))
    while td.contents and getattr(td.contents[-1], 'name', None) == 'br':
        td.contents[-1].extract()
for b in main.select('table.sched td.d b'):
    b.insert_after(' ')
for tr in main.select('table.sched tr.part'):
    td = tr.find('td')
    h = td.find('h3'); sub = td.find('span')
    td.clear()
    s = soup.new_tag('strong', style=f'font-size: 16px; color: {GARNET};'); s.string = h.get_text(strip=True)
    td.append(s)
    if sub:
        td.append(' · ' + sub.get_text(strip=True))
    td['style'] = 'background: #fffaf0'

# styles
for t in main.find_all('h2'):
    t['style'] = H2
for t in main.find_all('h3'):
    t['style'] = H3
for t in main.find_all('h4'):
    t['style'] = H4
for t in main.find_all('table'):
    t.attrs = {'border': '1', 'cellpadding': '6', 'style': TABLE}
for t in main.find_all(['th', 'td']):
    keep = {k: v for k, v in t.attrs.items() if k in ('colspan', 'rowspan')}
    extra = CELL + ('; background: #f3f4f6' if t.name == 'th' else '')
    if t.get('style'):
        extra = t['style'].rstrip(';') + '; ' + extra
    t.attrs = keep
    t['style'] = extra

for t in main.find_all(True):
    for k in [k for k in t.attrs if k == 'class' or k == 'id' or k.startswith('data-') or k.startswith('aria-')]:
        del t[k]
    if t.name == 'section':
        t.name = 'div'
for t in main.find_all('span'):
    if not t.attrs:
        t.unwrap()

body = main.decode_contents()
body = re.sub(r'\n\s*\n+', '\n', body)
head = f'''<!-- Canvas page body for COP 4610 Operating Systems. Built from ../index.html by canvas/build_home.py; push with push_to_canvas.ps1. -->
<div style="max-width: 1100px; margin: 0 auto; font-family: Arial, Helvetica, sans-serif; line-height: 1.55; color: #1f2937;">
<div style="border: 1px solid {GOLD}; border-left: 6px solid {GARNET}; padding: 14px 16px; margin: 0 0 18px; background: #fffaf0;">
  <p style="margin: 0;"><strong>Course materials:</strong> Lecture slides, demo code, and the syllabus are linked to the public course website, <a href="{BASE}" target="_blank" rel="noopener">{BASE}</a>. Canvas is the course hub for announcements and grades.</p>
</div>
<p style="margin: 0; color: #6b7280;">{kicker}</p>
<h1 style="font-size: 28px; line-height: 1.25; margin: 0 0 16px; color: {GARNET};">{title}</h1>
'''
out = head + body.strip() + '\n</div>\n'
open(f'{repo}/canvas/home.html', 'w', encoding='utf-8', newline='\n').write(out)
print('title:', title, '| bytes:', len(out.encode()))
print('left: scripts', out.count('<script'), '| svg', out.count('<svg'), '| class=', out.count('class='),
      '| rel links', len(re.findall(r'href="(?!https?:|mailto:)', out)), '| onclick', out.count('onclick'))
