#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static site generator for the Trade Films redesign.

    python3 build.py            -> builds ./docs (deployable static site)

Source: src/templates (Jinja2), src/data (catalog crawled from the current
site), src/content.py (copy), src/assets (css/js/img/fonts).
"""
import hashlib
import html
import json
import os
import re
import shutil
import sys
from collections import Counter, OrderedDict
from datetime import date

from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, 'src')
OUT = os.path.join(ROOT, 'docs')
sys.path.insert(0, SRC)
import content as C  # noqa: E402

DATA = json.load(open(os.path.join(SRC, 'data', 'catalog.json'), encoding='utf-8'))
LEGAL = json.load(open(os.path.join(SRC, 'data', 'legal.json'), encoding='utf-8'))
CATSEO = json.load(open(os.path.join(SRC, 'data', 'catseo.json'), encoding='utf-8'))
IMAGES = json.load(open(os.path.join(SRC, 'data', 'images.json'), encoding='utf-8'))
PATTERNS = json.load(open(os.path.join(SRC, 'data', 'patterns.json'), encoding='utf-8'))
YEAR_TEXT = json.load(open(os.path.join(SRC, 'data', 'years.json'), encoding='utf-8'))

SITE_URL = C.SITE['url']
TODAY = date.today().isoformat()
GOOGLE_CID = int('a163493094cc5490', 16)
C.SITE['google_reviews'] = 'https://maps.google.com/?cid=%d' % GOOGLE_CID

# ---------------------------------------------------------------- helpers

def money(v, cur='USD'):
    if v is None:
        return ''
    s = ('%.2f' % v).rstrip('0').rstrip('.')
    ip, _, fp = s.partition('.')
    ip = '{:,}'.format(int(ip)).replace(',', ' ')
    s = ip + ('.' + fp if fp else '')
    return s + ' грн' if cur == 'UAH' else '$' + s


def clean_text(s):
    s = s.replace("\\'", "'").replace('\xa0', ' ')
    return re.sub(r'\s+', ' ', s).strip()


def split_vals(v):
    return [x.strip() for x in v.split(', ') if x.strip()]


# ---------------------------------------------------------------- catalog model

# shop-wide paragraphs the original repeats in every product description (delivery/returns/review widget);
# delivery, payment and returns are shown in dedicated blocks on the product page instead.
BODY_BOILERPLATE = ('Відгуків про цей товар', 'Самовивіз з офісів', 'Ваше ім’я Ваш відгук', "Ваше ім'я Ваш відгук", 'Відповідно до законодавства України, обмін',
                    'Команда технологів', 'Доступна оплата онлайн', 'Додати відгук', 'Відгуки')

CAT_BY_KEY = OrderedDict((c['key'], c) for c in C.CATEGORIES)
PRODUCTS = DATA['products']

for slug, p in PRODUCTS.items():
    p['name'] = clean_text(p['name'])
    p['url'] = 'katalog/%s/' % slug
    pr = p['price']
    cur = pr.get('cur', 'USD')
    units = []
    if 'new' in pr:
        units.append(dict(u='roll' if pr.get('per_roll') else 'pc', price=pr['new'], label='за рулон' if pr.get('per_roll') else ''))
    else:
        if 'meter' in pr:
            units.append(dict(u='m', price=pr['meter'], label='м.п.'))
        if 'roll' in pr:
            units.append(dict(u='roll', price=pr['roll'], label='за рулон'))
        if 'single' in pr:
            units.append(dict(u='pc', price=pr['single'], label=''))
    if not units:
        units.append(dict(u='pc', price=None, label=''))
    p['cur'] = cur
    p['units'] = units
    p['sort_price'] = units[0]['price'] or 0
    p['sale'] = 'new' in pr
    if p['sale']:
        p['old'] = pr['old']
        p['discount'] = round((1 - pr['new'] / pr['old']) * 100) if pr['old'] else 0
    rl = pr.get('roll_len')
    p['roll_len'] = rl if rl and rl != '0' else None
    # facets
    f = OrderedDict()
    for k, v in p['specs']:
        if k in C.FACET_ORDER:
            f[k] = split_vals(v) if k == 'Виробник' else [v.strip()]
    f['Наявність'] = ['В наявності' if p['stock'] else 'Немає в наявності']
    p['facets'] = f
    p['brand_main'] = (f.get('Виробник') or [''])[0]
    p['body'] = [clean_text(b) for b in p['body'] if clean_text(b) and not clean_text(b).startswith(BODY_BOILERPLATE)]
    p['short'] = clean_text(p['short']).rstrip('.').rstrip()
    p['keyspecs'] = [(k, v) for k, v in p['specs'] if k in ('Формат рулону', 'Товщина плівки (мкм)', 'Поверхня', 'Тип плівки', 'Колір тонувальної плівки', 'Вид інструменту')][:4]
    chips = []
    for k in ('Формат рулону', 'Товщина плівки (мкм)', 'Поверхня', 'Колір тонувальної плівки'):
        for kk, vv in p['specs']:
            if kk == k and len(chips) < 3:
                chips.append(vv.replace(' мікрон', ' мкм'))
    p['chips'] = chips
    p['thumb'] = p['thumb'] or (p['gallery'][0] if p['gallery'] else '')
    p['gallery'] = p['gallery'] or [p['thumb']]
    p['main_cat'] = p['cats'][0]
    p['add'] = json.dumps(dict(unit=units[0]['u'], price=units[0]['price'], cur=cur), ensure_ascii=False, separators=(',', ':'))
    p['facet_attr'] = '|'.join('%s=%s' % (C.FACET_PARAM[k], v.replace('|', '/').replace('=', '-')) for k, vs in f.items() for v in vs)

# category stats
for key, c in CAT_BY_KEY.items():
    items = [s for s in DATA['cats'][key]['items'] if s in PRODUCTS]
    c['items'] = items
    c['count'] = len(items)
    prices = [PRODUCTS[s]['units'][0]['price'] for s in items if PRODUCTS[s]['units'][0]['price'] and PRODUCTS[s]['cur'] == 'USD' and PRODUCTS[s]['units'][0]['u'] in ('m', 'pc', 'roll')]
    mp = [PRODUCTS[s]['units'][0]['price'] for s in items if PRODUCTS[s]['units'][0]['u'] == 'm' and PRODUCTS[s]['cur'] == 'USD']
    c['from_price'] = money(min(mp)) + ' / м.п.' if mp else (money(min(prices)) if prices else '')
    c['faq'] = CATSEO.get(key, {}).get('faq', [])
    # facets
    facets = OrderedDict()
    for k in C.FACET_ORDER:
        cnt = Counter()
        for s in items:
            for v in PRODUCTS[s]['facets'].get(k, []):
                cnt[v] += 1
        if len(cnt) > 1 or (k == 'Виробник' and len(cnt) >= 1 and c['brands']):
            def sk(kv):
                m = re.match(r'([\d.,]+)', kv[0])
                return (0, float(m.group(1).replace(',', '.')), kv[0]) if m and k in ('Товщина плівки (мкм)', 'Формат рулону') else (1, -kv[1], kv[0])
            facets[k] = sorted(cnt.items(), key=sk)
    c['facets'] = facets
    c['brand_counts'] = {bn: sum(1 for s in items if bn in PRODUCTS[s]['facets'].get('Виробник', [])) for _, bn in c['brands']}
    c['brand_names'] = sorted({v for s in items for v in PRODUCTS[s]['facets'].get('Виробник', [])})

TOTAL_PRODUCTS = len(PRODUCTS)
NAME_COUNT = Counter(p['name'] for p in PRODUCTS.values())
SPECIALS = [s for s in DATA['specials'] if s in PRODUCTS]

# ---------------------------------------------------------------- jinja

env = Environment(loader=FileSystemLoader(os.path.join(SRC, 'templates')), autoescape=select_autoescape(['html']), trim_blocks=True, lstrip_blocks=True)
env.filters['money'] = money
env.filters['json'] = lambda o: Markup(json.dumps(o, ensure_ascii=False).replace('</', '<\\/'))
env.filters['initial'] = lambda s: (s or '?').strip()[0].upper()
LOGO_SVG = Markup(open(os.path.join(SRC, 'assets/img/ui/logo.svg'), encoding='utf-8').read().replace('<svg ', '<svg role="img" aria-label="Trade Films" '))

ASSET_VER = ''


def body_html(lines):
    """Turn scraped description lines into paragraphs and bullet lists."""
    out, ul = [], []

    def flush():
        if ul:
            out.append('<ul class="bullets">' + ''.join('<li>%s</li>' % html.escape(x) for x in ul) + '</ul>')
            ul.clear()
    for ln in lines:
        m = re.match(r'^\s*[-–—•·]\s*(.+)$', ln)
        if m:
            ul.append(m.group(1).rstrip(';').strip())
        else:
            flush()
            out.append('<p>%s</p>' % html.escape(ln))
    flush()
    return Markup(''.join(out))


env.globals.update(S=C.SITE, HOURS=C.HOURS, CATS=list(CAT_BY_KEY.values()), LOGO=LOGO_SVG, body_html=body_html, TOTAL_PRODUCTS=TOTAL_PRODUCTS,
                   OFFICES=C.OFFICES, YEAR=date.today().year, FACET_PARAM=C.FACET_PARAM, N_PATTERN_BRANDS=len(PATTERNS))

PAGES = []  # (path, priority)


def render(tpl, out_path, **ctx):
    depth = out_path.count('/')
    R = '../' * depth
    path = out_path[:-len('index.html')] if out_path.endswith('index.html') else out_path
    ctx.setdefault('canonical', SITE_URL + path)
    ctx.update(R=R, page_path=path, V=ASSET_VER, HOME=R or './')
    html_out = env.get_template(tpl).render(**ctx)
    html_out = re.sub(r'\n[ \t]*(?:\n[ \t]*)*', '\n', html_out)
    html_out = re.sub(r'\n\s*\n+', '\n', html_out)
    dest = os.path.join(OUT, out_path)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, 'w', encoding='utf-8') as fh:
        fh.write(html_out)
    if not ctx.get('noindex'):
        PAGES.append((path, ctx.get('priority', 0.5)))


def crumbs(*pairs):
    return [dict(name=n, url=u) for n, u in pairs]


def ld_breadcrumbs(cr):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': c['name'], 'item': SITE_URL + (c['url'] or '')} for i, c in enumerate(cr)]}


ORG_LD = {
    '@context': 'https://schema.org', '@type': 'Organization', 'name': 'Trade Films', 'url': SITE_URL,
    'logo': SITE_URL + 'assets/img/ui/icon-512.png', 'email': C.SITE['email'], 'telephone': C.SITE['phone'],
    'sameAs': [C.SITE['instagram'], C.SITE['facebook'], C.SITE['youtube'], C.SITE['tiktok']],
    'aggregateRating': {'@type': 'AggregateRating', 'ratingValue': C.SITE['rating'], 'reviewCount': C.SITE['reviews_count']},
    'address': {'@type': 'PostalAddress', 'addressLocality': 'Київ', 'streetAddress': 'вул. Костянтинівська, 71', 'addressCountry': 'UA'},
}


def faq_ld(items):
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items]}


# ---------------------------------------------------------------- assets

def build_assets():
    global ASSET_VER
    a_out = os.path.join(OUT, 'assets')
    shutil.copytree(os.path.join(SRC, 'assets', 'img'), os.path.join(a_out, 'img'))
    shutil.copytree(os.path.join(SRC, 'assets', 'fonts'), os.path.join(a_out, 'fonts'))
    os.makedirs(os.path.join(a_out, 'css'))
    os.makedirs(os.path.join(a_out, 'js'))
    css = open(os.path.join(SRC, 'assets/css/fonts.css'), encoding='utf-8').read() + '\n' + open(os.path.join(SRC, 'assets/css/main.css'), encoding='utf-8').read()
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    css = re.sub(r'\s+', ' ', css)
    css = re.sub(r'\s*([{}:;,>])\s*', r'\1', css).replace(';}', '}')
    css = css.replace('@media(', '@media (').replace(' and(', ' and (')
    js = open(os.path.join(SRC, 'assets/js/main.js'), encoding='utf-8').read()
    ASSET_VER = hashlib.md5((css + js).encode()).hexdigest()[:8]
    open(os.path.join(a_out, 'css/site.css'), 'w', encoding='utf-8').write(css)
    open(os.path.join(a_out, 'js/main.js'), 'w', encoding='utf-8').write(js)
    # search index
    idx = []
    for s, p in PRODUCTS.items():
        u = p['units'][0]
        price = (money(u['price'], p['cur']) + (' / м.п.' if u['u'] == 'm' else '')) if u['price'] else 'за запитом'
        idx.append(dict(t=p['name'], b=p['brand_main'], c=CAT_BY_KEY[p['main_cat']]['name'], u=p['url'], i=p['thumb'], p=price))
    json.dump(idx, open(os.path.join(a_out, 'search.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    json.dump(PATTERNS, open(os.path.join(a_out, 'patterns.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    # backend + misc
    shutil.copytree(os.path.join(ROOT, 'api'), os.path.join(OUT, 'api'))
    open(os.path.join(OUT, '.nojekyll'), 'w').close()


# ---------------------------------------------------------------- pages

def build_pages():
    cats = list(CAT_BY_KEY.values())
    home_cats = [CAT_BY_KEY[k] for k in ('antygravijna-plivka', 'tonuvalna-plivka', 'tonuvalna-plivka_atermalna-plivka', 'zahyst-lobovogo', 'plivka-na-fary', 'arhitekturna-plivka', 'instrumenty-ta-himiya')]
    community = ['about/xpel-9.webp', 'about/xpel-4.webp', 'about/xpel-1.webp', 'about/about-us-8.webp', 'about/xpel-2.webp', 'about/about-us-9.webp', 'about/xpel-7.webp', 'about/xpel-10.webp']
    render('pages/home.html', 'index.html', title='Trade Films — захисні та тонувальні плівки для авто: BRAWIX, XPEL, VAVILON',
           description="Офіційний дистриб'ютор BRAWIX і XPEL в Україні. Антигравійні, тонувальні, атермальні та архітектурні плівки, інструменти і база лекал. Відправка в день замовлення, доставка по Україні та Європі.",
           n_models=len(PATTERNS), home_cats=home_cats, brands=C.BRANDS, specials=[PRODUCTS[s] for s in SPECIALS], reviews=C.REVIEWS, reasons=C.REASONS,
           faq=C.HOME_FAQ, prices=C.PRICE_LISTS, community=community, ld=[ORG_LD, faq_ld(C.HOME_FAQ)], priority=1.0, is_home=True)

    # catalog hub
    cr = crumbs(('Головна', ''), ('Каталог', 'katalog/'))
    render('pages/catalog.html', 'katalog/index.html', title='Каталог плівок для авто та архітектури | Trade Films',
           description='Каталог Trade Films: антигравійні, тонувальні, атермальні, архітектурні плівки, захист лобового скла і фар, інструменти. %d позицій від BRAWIX, XPEL, VAVILON, SunFlex.' % TOTAL_PRODUCTS,
           crumbs=cr, cats=cats, ld=[ld_breadcrumbs(cr)], priority=0.9)

    # categories
    for c in cats:
        parent = CAT_BY_KEY.get(c.get('parent'))
        cr = [('Головна', ''), ('Каталог', 'katalog/')] + ([(parent['name'], parent['path'])] if parent else []) + [(c['name'], c['path'])]
        cr = crumbs(*cr)
        subs = []
        if c['key'] == 'tonuvalna-plivka':
            subs = [CAT_BY_KEY['tonuvalna-plivka_atermalna-plivka']]
        ld = [ld_breadcrumbs(cr)] + ([faq_ld(c['faq'])] if c['faq'] else [])
        render('pages/category.html', c['path'] + 'index.html', title=c['title'],
               description='%s %d позицій в наявності та під замовлення. Оригінальна продукція, відправка в день замовлення.' % (c['intro'], c['count']),
               crumbs=cr, c=c, products=[PRODUCTS[s] for s in c['items']], preset={}, subs=subs, h1=c['h1'], ld=ld, priority=0.9)
        # brand landing pages (keep original URLs)
        for bslug, bname in c['brands']:
            items = [s for s in c['items'] if bname in PRODUCTS[s]['facets'].get('Виробник', [])]
            if not items:
                continue
            bcr = crumbs(*([(x['name'], x['url']) for x in cr] + [(bname, c['path'] + bslug + '/')]))
            render('pages/category.html', c['path'] + bslug + '/index.html', title='%s %s — купити в Україні | Trade Films' % (c['name'], bname),
                   description='%s %s: %d позицій. Офіційний постачальник Trade Films, відправка в день замовлення, доставка по Україні та Європі.' % (c['name'], bname, len(items)),
                   crumbs=bcr, c=c, products=[PRODUCTS[s] for s in c['items']], preset={'Виробник': bname}, subs=subs,
                   h1='%s %s' % (c['h1'], bname), ld=[ld_breadcrumbs(bcr)], priority=0.7, brand_page=bname, shown_count=len(items))

    # specials
    cr = crumbs(('Головна', ''), ('Акції', 'specials/'))
    sp = dict(key='specials', path='specials/', name='Акції та розпродаж', h1='Акції та розпродаж', intro='Актуальні акційні пропозиції: антигравійні, тонувальні, архітектурні плівки та захист лобового скла зі знижкою.',
              facets=OrderedDict(), faq=[], count=len(SPECIALS), brands=[], brand_counts={}, img='cat/gwagon.webp', from_price='')
    render('pages/category.html', 'specials/index.html', title='Акції та знижки на плівки | Trade Films', description='Знижки та акційні пропозиції на плівки BRAWIX, XPEL, SunFlex у Trade Films.',
           crumbs=cr, c=sp, products=[PRODUCTS[s] for s in SPECIALS], preset={}, subs=[], h1=sp['h1'], ld=[ld_breadcrumbs(cr)], priority=0.8, is_specials=True)

    # products
    for s, p in PRODUCTS.items():
        c = CAT_BY_KEY[p['main_cat']]
        parent = CAT_BY_KEY.get(c.get('parent'))
        cr = crumbs(*([('Головна', ''), ('Каталог', 'katalog/')] + ([(parent['name'], parent['path'])] if parent else []) + [(c['name'], c['path']), (p['name'], p['url'])]))
        rel = [x for x in c['items'] if x != s]
        rel.sort(key=lambda x: (PRODUCTS[x]['brand_main'] != p['brand_main'],))
        related = [PRODUCTS[x] for x in rel[:8]]
        u = p['units'][0]
        price_txt = (money(u['price'], p['cur']) + (' за м.п.' if u['u'] == 'm' else '')) if u['price'] else 'ціна за запитом'
        desc = '%s — %s. %s Оригінальна продукція від Trade Films, відправка в день замовлення, доставка по Україні та Європі.' % (p['name'], price_txt, (p['short'][:110] + '…') if p['short'] else '')
        offer = {'@type': 'Offer', 'priceCurrency': p['cur'], 'availability': 'https://schema.org/' + ('InStock' if p['stock'] else 'OutOfStock'), 'url': SITE_URL + p['url']}
        if u['price']:
            offer['price'] = u['price']
        pld = {'@context': 'https://schema.org', '@type': 'Product', 'name': p['name'], 'image': p['gallery'][:5], 'description': ' '.join(p['body'])[:500] or p['name'], 'sku': s, 'offers': offer}
        if p['brand_main']:
            pld['brand'] = {'@type': 'Brand', 'name': p['brand_main']}
        buy = dict(slug=s, name=p['name'], thumb=p['thumb'], cur=p['cur'], rollLen=p['roll_len'], units=[dict(u=x['u'], price=x['price']) for x in p['units']])
        render('pages/product.html', p['url'] + 'index.html', title='%s%s — купити | Trade Films' % (p['name'], ' (акція)' if p['sale'] and NAME_COUNT[p['name']] > 1 else ''), description=desc, crumbs=cr, p=p, c=c,
               related=related, buy=buy, ld=[pld, ld_breadcrumbs(cr)], priority=0.6, og_image=p['gallery'][0])

    # patterns
    cr = crumbs(('Головна', ''), ('Каталог лекал', 'katalog-lekal/'))
    render('pages/patterns.html', 'katalog-lekal/index.html', title='Каталог лекал для авто — викрійки кузова та інтер’єру | Trade Films',
           description='Лекала (викрійки) для оклейки кузова та інтер’єру авто плівкою. %d марок авто, %d моделей. Оберіть авто та замовте викрійку — менеджер підтвердить вартість.' % (len(PATTERNS), sum(map(len, PATTERNS.values()))),
           crumbs=cr, parts=C.PATTERN_PARTS, n_brands=len(PATTERNS), n_models=sum(map(len, PATTERNS.values())), all_brands=sorted(PATTERNS, key=lambda b: b.lower()), PATTERNS_DATA=PATTERNS, top_brands=[b for b in ('Audi', 'BMW', 'Mercedes_Benz', 'Porsche', 'Tesla', 'Toyota', 'Lexus', 'Volkswagen', 'Land Rover', 'Range Rover') if b in PATTERNS],
           ld=[ld_breadcrumbs(cr)], priority=0.8)

    # prices
    cr = crumbs(('Головна', ''), ('Прайси', 'prajsy/'))
    render('pages/prices.html', 'prajsy/index.html', title='Прайс-листи на плівки BRAWIX, XPEL, VAVILON, SunFlex | Trade Films',
           description='Актуальні прайс-листи Trade Films у PDF: антигравійні, тонувальні, атермальні, архітектурні плівки, вінілова плівка та інструмент.',
           crumbs=cr, prices=C.PRICE_LISTS, ld=[ld_breadcrumbs(cr)], priority=0.8)

    # school
    cr = crumbs(('Головна', ''), ('Школа', 'shkola/'))
    school_faq = [('Скільки триває курс?', 'Курс триває два тижні (з понеділка по п’ятницю), по 8 годин на день — з 10:00 до 18:00.'),
                  ('Що входить у вартість?', 'Безпосередньо навчання, необхідна кількість поліуретанової плівки, інструмент та інші витратні матеріали.'),
                  ('Чи підійде курс новачкам?', 'Так. Курс INTERMEDIATE підходить і тим, хто лише збирається працювати з плівками, і тим, хто вже має досвід в обклеюванні автомобілів.'),
                  ('Чи видаєте документ після навчання?', 'Так. Після курсу всі учні проходять сертифікацію з теоретичної та практичної частини та отримують диплом майстра.')]
    render('pages/school.html', 'shkola/index.html', title='Школа поклейки антигравійної плівки — курси в Trade Films',
           description='Професійна школа поклейки антигравійної плівки: 2 тижні практики, до 3 учнів у групі, майстри з 10-річним стажем, диплом і місяць підтримки.',
           crumbs=cr, school=C.SCHOOL, faq=school_faq, ld=[ld_breadcrumbs(cr), faq_ld(school_faq)], priority=0.8)

    # about + years
    cr = crumbs(('Головна', ''), ('Про нас', 'pro-nas/'))
    years = []
    for y in C.YEARS:
        imgs = IMAGES['years'].get(str(y['y']), [])
        years.append(dict(y, img=imgs[0]['src'] if imgs else None))
    render('pages/about.html', 'pro-nas/index.html', title='Про Trade Films — історія, команда, бренди', description='Trade Films — постачальник захисних і тонувальних плівок в Україні: команда з 40 професіоналів, власний бренд BRAWIX, офіційний дистриб’ютор XPEL, офіси в Україні та Європі.',
           crumbs=cr, years=years, reasons=C.REASONS, ld=[ld_breadcrumbs(cr), ORG_LD], priority=0.7)
    ylist = [y['y'] for y in C.YEARS]
    for i, y in enumerate(C.YEARS):
        yc = crumbs(('Головна', ''), ('Про нас', 'pro-nas/'), (str(y['y']), '%d/' % y['y']))
        render('pages/year.html', '%d/index.html' % y['y'], title='Історія Trade Films: %d рік — %s' % (y['y'], y['title']), description=y['text'],
               crumbs=yc, y=y, text=YEAR_TEXT.get(str(y['y']), []), imgs=IMAGES['years'].get(str(y['y']), []),
               prev=ylist[i - 1] if i else None, years_all=ylist, next=ylist[i + 1] if i + 1 < len(ylist) else None, ld=[ld_breadcrumbs(yc)], priority=0.4)

    # contacts
    cr = crumbs(('Головна', ''), ('Контакти', 'kontakti/'))
    render('pages/contacts.html', 'kontakti/index.html', title='Контакти Trade Films — офіси в Україні та Європі, телефон, месенджери',
           description='Зв’яжіться з Trade Films: +38 067 423 13 41, Telegram, Viber. 11 офісів і представництв в Україні та 4 офіси в Європі.',
           crumbs=cr, ld=[ld_breadcrumbs(cr), ORG_LD], priority=0.8)

    # legal / info
    for key, slug, title, h1, lead in [
        ('dostavka', 'dostavka-ta-oplata', 'Доставка та оплата | Trade Films', 'Доставка та оплата', 'Відправляємо щодня (крім неділі) у день оформлення до 18:00. Плівка на відріз — у міцних тубусах.'),
        ('povernennya', 'povernennya-ta-obmin', 'Повернення та обмін | Trade Films', 'Повернення та обмін', 'Умови обміну та повернення товару відповідно до законодавства України.'),
        ('oferta', 'publichna-oferta', 'Публічна оферта | Trade Films', 'Публічна оферта', ''),
        ('polityka', 'polityka-konfidencijnosti', 'Політика конфіденційності | Trade Films', 'Політика конфіденційності', ''),
    ]:
        cr = crumbs(('Головна', ''), (h1, slug + '/'))
        body = LEGAL[key]
        # Cloudflare email obfuscation leftovers from the crawl -> plain mailto link
        body = re.sub(r'<a[^>]*email-protection[^>]*>.*?</a>', '<a href="mailto:%s">%s</a>' % (C.SITE['email'], C.SITE['email']), body)
        if key == 'dostavka':
            body = body.replace('«TRADE FIMS»', '«TRADE FILMS»')
        render('pages/info.html', slug + '/index.html', title=title, description=lead or h1 + ' — Trade Films', crumbs=cr, h1=h1, lead=lead,
               body=Markup(body), kind=key, ld=[ld_breadcrumbs(cr)], priority=0.3)

    render('pages/404.html', '404.html', title='Сторінку не знайдено | Trade Films', description='Сторінку не знайдено', noindex=True, crumbs=[])


def build_seo_files():
    urls = ''.join('<url><loc>%s%s</loc><lastmod>%s</lastmod><priority>%.1f</priority></url>' % (SITE_URL, html.escape(p), TODAY, pr) for p, pr in PAGES)
    open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>' % urls)
    open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\nDisallow: /api/\nSitemap: %ssitemap.xml\n' % SITE_URL)
    manifest = {'name': 'Trade Films', 'short_name': 'Trade Films', 'start_url': '/', 'display': 'standalone', 'background_color': '#01193e', 'theme_color': '#01193e',
                'icons': [{'src': 'assets/img/ui/icon-192.png', 'sizes': '192x192', 'type': 'image/png'}, {'src': 'assets/img/ui/icon-512.png', 'sizes': '512x512', 'type': 'image/png'}]}
    json.dump(manifest, open(os.path.join(OUT, 'site.webmanifest'), 'w'), ensure_ascii=False)


def check_slugs():
    reserved = {c['path'].split('/')[1] for c in CAT_BY_KEY.values()}
    clash = [s for s in PRODUCTS if s in reserved]
    if clash:
        raise SystemExit('Slug clash: %s' % clash)


if __name__ == '__main__':
    check_slugs()
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    build_assets()
    build_pages()
    build_seo_files()
    print('Built %d pages, %d products -> %s' % (len(PAGES) + 1, TOTAL_PRODUCTS, OUT))
