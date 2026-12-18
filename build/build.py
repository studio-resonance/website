#!/usr/bin/env python3
"""サイトのHTMLを生成するスクリプト。

使い方:  python3 build/build.py
- 実績は build/works.json を編集する（上にあるものほど新しい／トップに表示）
- 生成物は public/ に書き出され、Netlify は public/ をそのまま公開する
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
DOMAIN = "https://re-son.jp"
TOP_LIMIT = 6  # トップページに表示する実績の件数
GA_ID = "G-YE70W3HJYG"  # Googleアナリティクスの測定ID
CATEGORIES = ["CM（TV・WEB）", "TV番組", "行政", "PR動画", "採用動画", "セミナー・講演会収録", "YouTube"]

e = html.escape
works = json.loads((ROOT / "build" / "works.json").read_text(encoding="utf-8"))
news = sorted(json.loads((ROOT / "build" / "news.json").read_text(encoding="utf-8")), key=lambda n: n["date"], reverse=True)
NEWS_TOP_LIMIT = 3  # トップページに表示するNEWSの件数


def jdate(d):
    y, m, dd = d.split("-")
    return f"{y}.{m}.{dd}"


def news_list(items):
    rows = []
    for n in items:
        rows.append(f"""      <li class="news-item reveal">
        <a href="/news/{n['slug']}/">
          <time datetime="{n['date']}">{jdate(n['date'])}</time>
          <span class="news-cat">{e(n['category'])}</span>
          <span class="news-title">{e(n['title'])}</span>
          <span class="news-arrow" aria-hidden="true"></span>
        </a>
      </li>""")
    return '<ul class="news-list">\n' + "\n".join(rows) + "\n    </ul>"

for w in works:
    for c in w["categories"]:
        assert c in CATEGORIES, f"未定義のカテゴリ: {c}"


def head(title, description, path, noindex=False):
    url = DOMAIN + path
    robots = '\n<meta name="robots" content="noindex">' if noindex else ""
    return f"""<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">{robots}
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="株式会社スタジオレゾナンス">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{DOMAIN}/images/ogp.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/images/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;600;800&amp;family=Noto+Sans+JP:wght@400;500;700&amp;display=swap">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Shippori+Mincho+B1:wght@800&amp;text=%E3%80%8C%E4%BC%9D%E3%81%88%E3%81%9F%E3%81%84%E3%80%8D%E3%82%92%E6%98%A0%E5%83%8F%E3%81%AB%E3%80%82&amp;display=swap">
<link rel="stylesheet" href="/css/style.css">
<script>document.documentElement.classList.add('js')</script>
<!-- Googleアナリティクス -->
<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GA_ID}');</script>
"""


HEADER = """<header class="header" id="header">
  <div class="wrap header-inner">
    <a class="logo" href="/">STUDIO RESONANCE</a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="メニューを開く">
      <span></span><span></span><span></span>
    </button>
    <nav class="nav" id="site-nav" aria-label="メインメニュー">
      <a href="/works/">WORKS</a>
      <a href="/clients/">CLIENTS</a>
      <a href="/news/">NEWS</a>
      <a href="/#service">SERVICE</a>
      <a href="/#equipment">EQUIPMENT</a>
      <a href="/#company">COMPANY</a>
      <a class="btn btn-accent" href="/#contact">お問い合わせ</a>
    </nav>
  </div>
</header>
"""

FOOTER = """<footer class="footer pattern-dark" data-header="dark">
  <div class="wrap footer-inner">
    <div>
      <p class="footer-name">株式会社スタジオレゾナンス</p>
      <p class="footer-addr">沖縄県那覇市首里汀良町2-7-20 あしゃぎガーデン102</p>
    </div>
    <nav aria-label="フッターメニュー">
      <a href="/works/">WORKS</a><a href="/clients/">CLIENTS</a><a href="/news/">NEWS</a><a href="/#service">SERVICE</a><a href="/#equipment">EQUIPMENT</a><a href="/#company">COMPANY</a><a href="/#contact">CONTACT</a><a href="/privacy/">プライバシーポリシー</a>
    </nav>
    <p class="copy">© 2026 STUDIO RESONANCE Inc.</p>
  </div>
</footer>
<script src="/js/main.js" defer></script>
</body>
</html>
"""


def card(w, index):
    title = e(w["title"])
    if "instagram" in w:
        ig = w["instagram"]
        thumb = (f'<div class="thumb thumb-ig"><iframe src="https://www.instagram.com/reel/{ig}/embed/" '
                 f'title="{title}（Instagram）" loading="lazy" scrolling="no" allowtransparency="true"></iframe></div>')
    else:
        yt = w["youtube"]
        thumb = (f'<button type="button" class="thumb" data-yt="{yt}" aria-label="再生：{title}">'
                 f'<img src="https://i.ytimg.com/vi/{yt}/hqdefault.jpg" alt="" loading="lazy">'
                 f'<span class="play" aria-hidden="true"></span></button>')
    rows = f"<dt>クライアント</dt><dd>{e(w['client'])}</dd>"
    if w.get("agency"):
        rows += f"<dt>広告代理店</dt><dd>{e(w['agency'])}</dd>"
    if w.get("extra"):
        rows += f"<dt>{e(w['extra'][0])}</dt><dd>{e(w['extra'][1])}</dd>"
    rows += f"<dt>担当</dt><dd>{e(w['role'])}</dd>"
    return f"""      <article class="work reveal" data-cat="{e('|'.join(w['categories']))}">
        {thumb}
        <span class="cat">{e('／'.join(w['categories']))}</span>
        <h3 class="title">{title}</h3>
        <dl class="credit">{rows}</dl>
      </article>"""


def filters():
    btns = ['<button type="button" data-filter="all" aria-pressed="true">すべて</button>']
    btns += [f'<button type="button" data-filter="{e(c)}" aria-pressed="false">{e(c)}</button>' for c in CATEGORIES]
    return ('<div class="filters" role="group" aria-label="カテゴリで絞り込み">\n        '
            + "\n        ".join(btns) + "\n      </div>")


def works_grid(limit=None):
    attr = f' data-limit="{limit}"' if limit else ""
    cards = "\n".join(card(w, i) for i, w in enumerate(works))
    return f'<div class="works-grid"{attr}>\n{cards}\n    </div>'


def write(path, text):
    p = PUBLIC / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


# ---------------------------------------------------------------- トップページ
index_body = (ROOT / "build" / "index.body.html").read_text(encoding="utf-8")
index_body = index_body.replace("{{WORKS_FILTERS}}", filters()).replace("{{WORKS_GRID}}", works_grid(TOP_LIMIT)).replace("{{NEWS_LIST}}", news_list(news[:NEWS_TOP_LIMIT]))
write("index.html",
      head("株式会社スタジオレゾナンス｜沖縄の映像制作会社",
           "株式会社スタジオレゾナンスは、沖縄・那覇を拠点に企画・撮影・編集まで一貫して手がける映像制作会社です。企業PR・ブランドムービー、採用動画、セミナー収録、広告・SNS動画、YouTube番組制作に対応します。",
           "/")
      + """<script type="application/ld+json">
{"@context":"https://schema.org","@type":"Organization","name":"株式会社スタジオレゾナンス","alternateName":"STUDIO RESONANCE","url":"https://re-son.jp/","foundingDate":"2022-02","address":{"@type":"PostalAddress","postalCode":"903-0806","addressRegion":"沖縄県","addressLocality":"那覇市","streetAddress":"首里汀良町2-7-20 あしゃぎガーデン102","addressCountry":"JP"}}
</script>
</head>
<body>
""" + HEADER + index_body + FOOTER)

# ---------------------------------------------------------------- 実績一覧
write("works/index.html",
      head("制作実績｜株式会社スタジオレゾナンス",
           "株式会社スタジオレゾナンスの制作実績一覧。CM、TV番組、行政のPR・採用動画、セミナー・講演会収録、YouTube番組など。",
           "/works/")
      + "</head>\n<body>\n" + HEADER + f"""<main class="page-works">
<section class="sec pattern-light">
  <div class="wrap">
    <div class="sec-head reveal">
      <div>
        <h1 class="sec-en">WORKS</h1>
        <p class="sec-ja">制作実績</p>
      </div>
      {filters()}
    </div>
    {works_grid()}
    <div class="more reveal"><a class="btn btn-accent" href="/#contact">映像の相談をする</a></div>
  </div>
</section>
</main>
""" + FOOTER)


# ---------------------------------------------------------------- 下層ページ
def simple_page(path, title, description, body, noindex=False):
    write(path, head(f"{title}｜株式会社スタジオレゾナンス", description, "/" + path.replace("index.html", ""), noindex)
          + "</head>\n<body>\n" + HEADER
          + f'<main class="page pattern-light">\n  <div class="wrap">\n{body}\n  </div>\n</main>\n' + FOOTER)


simple_page("clients/index.html", "取引実績", "株式会社スタジオレゾナンスの取引実績（お取引先・クライアント）一覧。",
            (ROOT / "build" / "clients.body.html").read_text(encoding="utf-8"))
simple_page("privacy/index.html", "プライバシーポリシー", "株式会社スタジオレゾナンスのプライバシーポリシー。",
            (ROOT / "build" / "privacy.body.html").read_text(encoding="utf-8"))
simple_page("thanks/index.html", "送信完了", "お問い合わせを受け付けました。", """    <h1>THANK YOU</h1>
    <p class="page-sub">送信完了</p>
    <p>お問い合わせいただき、ありがとうございます。内容を確認のうえ、3営業日以内にご返信いたします。</p>
    <p>3営業日を過ぎても返信がない場合は、お手数ですが再度お問い合わせください。</p>
    <p class="page-actions"><a class="btn btn-dark" href="/">トップページへ戻る</a></p>""", noindex=True)
simple_page("404.html", "ページが見つかりません", "お探しのページが見つかりませんでした。", """    <h1>404</h1>
    <p class="page-sub">お探しのページが見つかりませんでした。</p>
    <p class="page-actions"><a class="btn btn-dark" href="/">トップページへ戻る</a></p>""", noindex=True)

# ---------------------------------------------------------------- NEWS
write("news/index.html",
      head("NEWS｜株式会社スタジオレゾナンス", "株式会社スタジオレゾナンスのお知らせ・ニュース一覧。", "/news/")
      + "</head>\n<body>\n" + HEADER + f"""<main class="page-news">
<section class="sec pattern-light">
  <div class="wrap news-wrap">
    <div class="sec-head reveal">
      <div>
        <h1 class="sec-en">NEWS</h1>
        <p class="sec-ja">お知らせ</p>
      </div>
    </div>
    {news_list(news)}
  </div>
</section>
</main>
""" + FOOTER)

for i, n in enumerate(news):
    body = "\n".join(f"      <p>{e(p)}</p>" for p in n["body"])
    links = "".join(f'<a class="btn btn-accent" href="{e(u)}">{e(t)}</a>' for t, u in n.get("links", []))
    desc = n["body"][0][:110]
    write(f"news/{n['slug']}/index.html",
          head(f"{n['title']}｜NEWS｜株式会社スタジオレゾナンス", desc, f"/news/{n['slug']}/")
          + "</head>\n<body>\n" + HEADER + f"""<main class="page pattern-light">
  <article class="wrap article">
    <p class="article-meta"><time datetime="{n['date']}">{jdate(n['date'])}</time><span class="news-cat">{e(n['category'])}</span></p>
    <h1 class="article-title">{e(n['title'])}</h1>
    <div class="article-body">
{body}
    </div>
    {f'<p class="article-links">{links}</p>' if links else ''}
    <p class="article-back"><a href="/news/"><span aria-hidden="true">← </span>NEWS一覧へ</a></p>
  </article>
</main>
""" + FOOTER)

urls = ["/", "/works/", "/clients/", "/news/"] + [f"/news/{n['slug']}/" for n in news] + ["/privacy/"]
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + "".join(f"  <url><loc>{DOMAIN}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
print("built:", len(works), "works,", len(news), "news")
