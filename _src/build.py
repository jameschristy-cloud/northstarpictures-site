#!/usr/bin/env python3
"""Builds the bilingual static site from _src/template.html (the original single page).
Usage: python3 _src/build.py [--staging]   (staging adds noindex and blocks crawlers)"""
import datetime, re, subprocess
import hashlib
import json, re, sys, copy, pathlib
from bs4 import BeautifulSoup

SRC = pathlib.Path(__file__).resolve().parent
OUT = SRC.parent
STAGING = '--staging' in sys.argv
BASE = 'https://www.northstarpictures.jp'
UPDATED = '2026-12-10'
IMDB = 'https://www.imdb.com/title/tt8572290/'
TPL = (SRC / 'template.html').read_text()
soup0 = BeautifulSoup(TPL, 'html.parser')

# "Join us" in the Kickstarter text links to the newsletter page in each language
_lead = soup0.find(id='support').select_one('p.lead')
_nl = 'https://sites.google.com/northstarpictures.jp/kaiju-confirmed-ja/newsletter'
def _join(text, old, before, words, after, href):
    assert old in text, old
    link = f'<a href="{href}" target="_blank" rel="noopener" style="color:var(--bone);text-decoration:none;border-bottom:1px solid var(--red)">{words}</a>'
    return text.replace(old, before + link + after)
_lead['data-en'] = _join(_lead['data-en'], 'This is our first chapter.', '', 'Join us', ' in our first chapter.', _nl + '-en')
_ja_end = 'この短編が、『カイジュウ』の第一章です。'
assert _ja_end in _lead['data-ja']
_lead['data-ja'] = _lead['data-ja'].replace(_ja_end, f'『カイジュウ』の第一章に、ぜひご参加ください。<br><a href="{_nl}" target="_blank" rel="noopener" style="display:inline-block;margin-top:12px;color:var(--bone);text-decoration:none;border-bottom:1px solid var(--red)">ニュースレターを受け取る</a>')

def frag(html): return BeautifulSoup(html, 'html.parser')
def url(lang, path): return ('/ja' if lang == 'ja' else '') + path
def T(en, ja, lang): return ja if lang == 'ja' else en
def both(tag, en, ja, attrs=''):
    q = lambda s: s.replace('&', '&amp;').replace('"', '&quot;')
    return f'<{tag} {attrs} data-en="{q(en)}" data-ja="{q(ja)}">{en}</{tag}>'

# ---------- CSS ----------
css = '\n'.join(s.string for s in soup0.find_all('style'))
css = css.replace('.lang button[aria-pressed="true"]', '.lang a[aria-current="true"]').replace('.lang button', '.lang a')
css = re.sub(r'(\.sec|#film|#news|#stills|#privacy|#disclaimer|#plan|html\[lang=ja\] \.sec|html\[lang=ja\] #plan) h2\b', r'\1 :is(h1,h2)', css)
css = css.replace('url(', 'url(/').replace('url(/"data:', 'url("data:')
css += '''
html[lang=en] .drawer-panel .dl{font-family:"Barlow Semi Condensed",var(--body);font-weight:600;letter-spacing:.03em}
.lang a{display:flex;align-items:center;justify-content:center;text-decoration:none;line-height:normal}
body.sub main>:first-child{border-top:0}
.pagelinks{display:flex;flex-wrap:wrap;gap:14px;margin-top:32px}
#support{scroll-margin-top:40px}.sec h1{max-width:none}.sec h1+.creature{margin-top:22px}
@media (max-width:600px){.sec .kicker{font-size:12px;letter-spacing:.14em;white-space:nowrap}}
@media (max-width:340px){.sec .kicker{font-size:11px;letter-spacing:.08em}}
@media (max-width:700px){#film h1{font-size:min(7.8vw,calc((100vw - 48px) / 11));white-space:nowrap}}
.sec .pagelinks+.creature{margin-top:48px}
html[lang=ja] .sec h1{word-break:auto-phrase;font-size:clamp(34px,9vw,80px);max-width:none}
.prose{max-width:62ch}.prose p{color:var(--mute);margin-top:18px}.prose a{border-bottom:1px solid var(--red);text-decoration:none}
.prose h2.sub,.sec .prose h2{font-size:clamp(28px,4vw,40px);margin-top:48px;max-width:none}
.facts{margin:28px 0 0;display:grid;grid-template-columns:minmax(0,14em) minmax(0,1fr);border-top:1px solid var(--line);max-width:760px}
.facts dt,.facts dd{margin:0;padding:12px 0;border-bottom:1px solid var(--line)}.facts dt{color:var(--mute);font-size:14px;padding-right:16px}
@media (max-width:560px){.facts{grid-template-columns:minmax(0,1fr)}.facts dt{border:0;padding-bottom:0}}
.watch{position:relative;aspect-ratio:16/9;margin-top:36px;border:1px solid var(--line)}.watch iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
@media (max-width:700px),(max-height:600px) and (pointer:coarse){.watch{display:none}}
.cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;margin-top:36px}@media (max-width:760px){.cards{grid-template-columns:minmax(0,1fr)}}
.card{border:1px solid var(--line);padding:0 0 24px}.card img{display:block;width:100%;height:auto;aspect-ratio:16/9;object-fit:contain;background:#000}.card>*:not(img){margin:14px 22px 0}.card{container-type:inline-size}.card h2{font-family:var(--display);font-size:30px;font-size:min(30px,calc((100cqw - 44px) / 11));line-height:1.15;max-width:none;white-space:nowrap}.card p{color:var(--mute)}
/* menu: fit on one screen, page stays put */
html.menu-open{overflow:hidden}
.drawer-bg{touch-action:none}
.drawer-panel{overflow-y:auto;overscroll-behavior:contain;gap:0;padding:12px 24px calc(12px + env(safe-area-inset-bottom))}
.drawer-panel>*{flex:none}
.drawer-x{margin-bottom:4px;padding:8px 14px}
.drawer-panel .dl{font-size:clamp(18px,3.4vh,26px);line-height:1.25;padding:clamp(7px,1.5vh,14px) 0}
@media (max-width:700px){.drawer-panel{width:100%;border-right:0;padding-left:20px;padding-right:20px}.drawer-x{margin-bottom:10px}.drawer-panel .dl{padding:clamp(8px,1.8vh,18px) 0;font-size:min(clamp(20px,4.3vh,32px),7.4vw);letter-spacing:.02em}.drawer-panel .dl{flex:1 1 auto;max-height:56px;display:flex;align-items:center;padding:2px 0}}
/* Desktop uses the same timed subtitles and language picker as mobile. */
@media (any-hover:hover) and (any-pointer:fine){
.modal.open:not(.bigsubs) .box{height:auto;width:min(1100px,100%,calc((100vh - 160px)*16/9));width:min(1100px,100%,calc((100dvh - 160px)*16/9))}
.modal.open:not(.bigsubs) .frame{height:auto;aspect-ratio:16/9}
.modal.open:not(.bigsubs) .subs{display:block;min-height:2.5em;margin-top:8px;color:#fff;font-size:clamp(20px,2.65vw,36px);font-weight:700;line-height:1.25;text-align:center;text-wrap:balance}
.modal.open:not(.bigsubs) .subctl{display:flex;gap:8px;justify-content:center;flex-wrap:wrap;margin-top:8px}
.modal.open:not(.bigsubs) .subctl :is(button,select){min-height:36px;font-size:14px}
.modal.open:not(.bigsubs) #tzoom{display:none}
.modal.open:not(.bigsubs) #tfull:not([hidden]){display:inline-block}
}
'''
(OUT / 'site.css').write_text(css)

# ---------- JS (language preference, teaser player, menu) ----------
js = soup0.find_all('script')[-1].string
teaser = js[js.index('  (function(){\n    var m=document.getElementById(\'tmodal\')'):js.index('  (function(){\n    var views=')]
extra = '''
(function(){
  var d=document.getElementById('drawer'),b=document.getElementById('menubtn');
  function set(o){d.classList.toggle('open',o);d.setAttribute('aria-hidden',o?'false':'true');d.inert=!o;b.setAttribute('aria-expanded',o?'true':'false');document.documentElement.classList.toggle('menu-open',o);}
  var p=d.querySelector('.drawer-panel');
  d.addEventListener('touchmove',function(e){if(!p.contains(e.target)||p.scrollHeight<=p.clientHeight)e.preventDefault();},{passive:false});
  d.inert=true;
  b.addEventListener('click',function(){set(true);});
  d.addEventListener('click',function(e){if(e.target.closest('[data-close]'))set(false);});
  document.addEventListener('keydown',function(e){if(e.key==='Escape')set(false);});
  ['en','ja'].forEach(function(l){var a=document.getElementById('b-'+l);a.addEventListener('click',function(){try{localStorage.setItem('nsp-lang',l)}catch(e){}});});
  function filmView(){var film=document.body.getAttribute('data-film');if(film&&window.gtag)gtag('event','film_page_view',{film:film,page_language:document.documentElement.lang});}
  filmView();

  // change pages in place: only the content under the header is swapped, each page keeps its own address
  if(!window.fetch||!window.history.pushState||!window.DOMParser)return;
  var cache={},here=location.pathname,turn=0;
  // Film routes load their own styles and scripts; never swap just their body.
  function filmRoute(path){return /^\/(?:ja\/)?films?(?:\/|$)/.test(path);}
  function get(path){
    if(!cache[path]){
      cache[path]=fetch(path,{credentials:'same-origin'}).then(function(r){if(!r.ok)throw 0;return r.text();});
      cache[path].catch(function(){delete cache[path];});
    }
    return cache[path];
  }
  function swap(html){
    var n=new DOMParser().parseFromString(html,'text/html'),m=n.querySelector('main');
    if(!m||n.documentElement.lang!==document.documentElement.lang)throw 0;
    document.querySelector('main').replaceWith(document.adoptNode(m));
    document.title=n.title;
    document.body.className=n.body.className;
    if(n.body.hasAttribute('data-film'))document.body.setAttribute('data-film',n.body.getAttribute('data-film'));else document.body.removeAttribute('data-film');
    ['link[rel="canonical"]','meta[name="description"]'].forEach(function(q){var a=document.head.querySelector(q),c=n.head.querySelector(q);if(a&&c)a.replaceWith(document.adoptNode(c));});
    ['b-en','b-ja'].forEach(function(id){document.getElementById(id).setAttribute('href',n.getElementById(id).getAttribute('href'));});
    var now=n.querySelectorAll('header nav a.l');
    [].forEach.call(document.querySelectorAll('header nav a.l'),function(a,i){if(now[i]&&now[i].hasAttribute('aria-current'))a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});
  }
  function show(url,push,y){
    var mine=++turn;
    get(url.pathname).then(function(html){
      if(mine!==turn)return;
      if(push){history.replaceState({y:window.scrollY},'');history.pushState({y:0},'',url.pathname+url.hash);}
      swap(html);here=url.pathname;
      var t=url.hash&&document.getElementById(url.hash.slice(1));
      set(false);
      if(t)t.scrollIntoView({behavior:'instant'});else window.scrollTo({top:y||0,behavior:'instant'});
      filmView();
    }).catch(function(){if(mine===turn){if(push)location.assign(url.href);else location.reload();}});
  }
  document.addEventListener('click',function(e){
    if(e.defaultPrevented||e.button||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey)return;
    var a=e.target.closest&&e.target.closest('a[href]');
    if(!a||a.target||a.hasAttribute('download')||a.closest('.lang'))return;
    var url=new URL(a.href,location.href);
    if(url.origin!==location.origin||url.pathname.slice(-1)!=='/')return;
    if(url.pathname===here){
      if(a.closest('#drawer')){e.preventDefault();set(false);window.scrollTo({top:0,behavior:'instant'});}
      return;
    }
    if(filmRoute(here)||filmRoute(url.pathname))return;
    e.preventDefault();show(url,true);
  });
  window.addEventListener('popstate',function(e){
    set(false);
    if(location.pathname!==here&&(filmRoute(here)||filmRoute(location.pathname))){turn++;location.reload();return;}
    if(location.pathname!==here)show(new URL(location.href),false,e.state&&e.state.y);else turn++;
  });
  window.addEventListener('pageshow',function(){set(false);});
  // fetch the menu pages ahead of the tap (plain downloads, a few kilobytes each)
  function warm(){var c=navigator.connection;if(c&&c.saveData)return;[].forEach.call(d.querySelectorAll('a.dl'),function(a){var u=a.getAttribute('href');if(u!==here&&!filmRoute(u))get(u).catch(function(){});});}
  if(document.readyState==='complete')setTimeout(warm,200);else window.addEventListener('load',function(){setTimeout(warm,200);});
})();
'''
# Keep structured data on the same domain-restricted embed as the player.
teaser_embed_url = re.search(r'https://player\.vimeo\.com/video/\d+', teaser).group()
(OUT / 'site.js').write_text(teaser + extra)

GA = soup0.find_all('script')[1].string.replace(
    "else if(h.indexOf('imdb.com')>-1)", "else if(h.indexOf('kickstarter.com')>-1)gtag('event','kickstarter_click',{page_language:l});\nelse if(h.indexOf('imdb.com')>-1)")

V = {n: hashlib.sha1((OUT / n).read_bytes()).hexdigest()[:8] for n in ('site.css', 'site.js')}

# ---------- page content ----------
def sec(i): return str(soup0.find(id=i))
hero = str(soup0.find(id='hero')).replace('href="#"', 'href="#video-teaser"')

def section(sid, inner):
    return f'<section class="sec" id="{sid}"><div class="wrap">{inner}</div></section>'

def kicker(en, ja): return both('p', en, ja, 'class="kicker"')
def h1(en, ja): return both('h1', en, ja)
def h2(en, ja): return both('h2', en, ja)
def P(en, ja): return both('p', en, ja)
def btn(href, en, ja, cls='btn', more=''):
    return both('a', en, ja, f'class="{cls}" href="{href}" {more}')
def L(path): return f'@@{path}@@'          # replaced per language
NEWS_BTN = str(soup0.select_one('.step.now a.btn'))
TEASER_BTN = lambda: btn('#video-teaser', 'WATCH THE TEASER', '予告編を見る', 'btn red', 'data-teaser="1"')
def facts(rows):
    return '<dl class="facts">' + ''.join(both('dt', a, b) + both('dd', c, d) for a, b, c, d in rows) + '</dl>'

home_intro = section('about', kicker('The series', '作品について') +
    h2('An original monster story from Japan', '日本発のオリジナル怪獣映画') + '<div class="prose">' +
    P('KAIJU is an original series of sci-fi action horror films from North Star Pictures, filmed in Japan.',
      '『カイジュウ』（KAIJU）は、ノース・スター・ピクチャーズが日本ロケで挑むオリジナルのSFアクションホラー映画シリーズです。') +
    P(f'The short film <a href="{L("/films/the-forbidden-land/")}">KAIJU: The Forbidden Land</a> is in production. The feature film <a href="{L("/films/island-of-fire/")}">KAIJU: Island of Fire</a> is in development. A <a href="{L("/kickstarter/")}">Kickstarter campaign</a> in January 2027 will support completion of the short film.',
      f'短編映画<a href="{L("/films/the-forbidden-land/")}">『カイジュウ：禁断の地』</a>は制作中、長編映画<a href="{L("/films/island-of-fire/")}">『カイジュウ：火の島』</a>は企画開発中です。2027年1月には、短編映画の完成に向けた<a href="{L("/kickstarter/")}">Kickstarterキャンペーン</a>を予定しています。') +
    '</div>')

def card(img, w, h, alt_en, alt_ja, title_en, title_ja, hook_en, hook_ja, status_en, status_ja, path):
    return (f'<article class="card"><img src="/{img}" width="{w}" height="{h}" alt="{alt_en}" data-alt-ja="{alt_ja}">' +
            h2(title_en, title_ja) + P(hook_en, hook_ja) + kicker(status_en, status_ja) +
            '<p>' + btn(L(path), 'About this film', '作品の詳細') + '</p></article>')

films = section('film-index', kicker('Films', '作品紹介') + h1('KAIJU films', '『カイジュウ』作品紹介') + '<div class="cards">' +
    card('kaiju-concept.jpg', 1800, 945, 'Concept render of the KAIJU creature beside a person for scale', '人物と並べた怪獣のコンセプトCG',
         'KAIJU: The Forbidden Land', "<span class='nw'>カイジュウ：</span><span class='nw'>禁断の地</span>", 'Soldiers face off with the Kaiju in a full action sequence, shot on location in Japan.', '兵士たちが怪獣と対峙する、日本ロケのSFアクションホラー。', 'Short film · In production', '短編映画・制作中', '/films/the-forbidden-land/') +
    card('s-volcano.jpg', 1600, 667, 'An erupting volcano at night', '夜の火山の噴火',
         'KAIJU: Island of Fire', "<span class='nw'>カイジュウ：</span><span class='nw'>火の島</span>", 'Everyone stationed on a remote Japanese island has vanished. The task force sent to find them is not alone.', '日本の離島で、駐留していた軍関係者と科学者が全員、姿を消した。捜索に向かった部隊を待ち受けていたのは、島に潜む謎の怪獣だった。', 'Feature film · In development', '長編映画・企画・開発中', '/films/island-of-fire/') + '</div>')

film_sec = soup0.find(id='film')
narr = film_sec.select('.narr')
short_text = str(narr[0 + 1].find('p'))          # short film description
feature_ps = ''.join(str(p) for p in narr[-1].find_all('p'))
creature = str(film_sec.select_one('figure.creature'))
def still(name, en, ja, w=1600, h=667):
    return f'<figure class="creature"><img src="/{name}" width="{w}" height="{h}" loading="lazy" alt="{en}" data-alt-ja="{ja}"></figure>'
filmloc = P('Shot on location in Japan', '日本ロケ作品').replace('<p ', '<p class="film-loc" ')
title_style = 'style="color:var(--red)"'

short = section('film', kicker('Short film · In production', '短編映画・制作中') +
    both('h1', 'KAIJU: The Forbidden Land', 'カイジュウ：禁断の地', title_style) + filmloc + creature +
    f'<div class="narr short top">{short_text}</div>' +
    still('s-smoke.jpg', 'Soldiers advancing through smoke, from the teaser', '煙の中を進む兵士たち（予告編より）') +
    facts([('Format', '形式', 'Short film', '短編映画'), ('Genre', 'ジャンル', 'Sci-fi action horror', 'SFアクションホラー'),
           ('Status', '制作状況', 'In production', '制作中'), ('Production company', '制作会社', 'North Star Pictures', 'ノース・スター・ピクチャーズ合同会社'),
           ('Kickstarter', 'クラウドファンディング', 'Launching January 2027', '2027年1月開始予定')]) +
    '<div class="pagelinks">' + btn(L('/kickstarter/') + '#support', 'THE KICKSTARTER', 'Kickstarterについて') +
    btn(L('/films/island-of-fire/'), 'THE FEATURE FILM', '長編映画の詳細を見る') + '</div>')

feature = section('film', kicker('Feature film · In development', '長編映画・企画・開発中') +
    both('h1', 'KAIJU: Island of Fire', 'カイジュウ：火の島', title_style) +
    still('s-volcano.jpg', 'An erupting volcano at night', '夜の火山の噴火') +
    f'<div class="narr short top">{feature_ps}</div>' +
    facts([('Format', '形式', 'Feature film', '長編映画'), ('Status', '制作状況', 'In development', '企画・開発中'),
           ('Casting', 'キャスト', 'In progress', 'キャスティング進行中'),
           ('Production company', '制作会社', 'North Star Pictures', 'ノース・スター・ピクチャーズ合同会社')]) +
    '<div class="pagelinks">' + btn(L('/news/'), 'PRESS COVERAGE', 'メディア掲載情報') +
    btn(L('/films/the-forbidden-land/'), 'THE SHORT FILM', '短編映画の詳細を見る') + '</div>')

kick = sec('plan') + sec('support')

news_sec = copy.copy(soup0.find(id='news'))
h = news_sec.find('h2'); h.name = 'h1'
s = str(news_sec)
for a, b in [(', and says the film is in production in Japan for 2026.', '.'),
             ('記事によると、撮影は日本で進んでおり、2026年の公開を目指しているとのことです。', ''),
             (', and calls the film a giant-monster release for this year.', '.')]:
    assert a in s, a
    s = s.replace(a, b)
note = P(f'<strong>Note:</strong> earlier reports may reflect earlier production plans, including titles, status and release timing. For current information, use the <a href="#facts">fact sheet below</a>, updated December 10, 2026.',
         '<strong>ご注意：</strong>過去の報道には、当時の制作計画（タイトル、制作状況、公開時期など）が含まれる場合があります。最新の情報は、2026年12月10日更新の<a href="#facts">作品データ</a>をご覧ください。')
s = s.replace('<div class="nfeat">', f'<div class="prose">{note}</div><div class="nfeat">', 1)
factsheet = ('<div class="prose" id="facts">' + h2('Fact sheet and press kit', '作品データ・プレスキット') +
    P('Current as of December 10, 2026.', '2026年12月10日現在') + '</div>' +
    facts([('Production company', '制作会社', 'North Star Pictures (ノース・スター・ピクチャーズ合同会社)', 'ノース・スター・ピクチャーズ合同会社（North Star Pictures）'),
           ('Series', '作品シリーズ', 'KAIJU, original sci-fi action horror filmed in Japan', '『カイジュウ』（KAIJU）日本ロケのSFアクションホラー'),
           ('Short film', '短編映画', 'KAIJU: The Forbidden Land. In production.', 'カイジュウ：禁断の地（制作中）'),
           ('Feature film', '長編映画', 'KAIJU: Island of Fire. In development.', 'カイジュウ：火の島（企画・開発中）'),
           ('Crowdfunding', 'クラウドファンディング', 'Kickstarter, January 2027, to support completion of the short film', 'Kickstarter（2027年1月）短編映画の完成に向けた支援募集'),
           ('Press contact', '取材のお問い合わせ', '<a href="mailto:press@northstarpictures.jp">press@northstarpictures.jp</a>', '<a href="mailto:press@northstarpictures.jp">press@northstarpictures.jp</a>')]) +
    '<div class="pagelinks">' + btn('/press/north-star-pictures-kaiju-press-kit.zip', 'DOWNLOAD THE PRESS KIT (ZIP)', 'プレスキットをダウンロード（ZIP）', 'btn red', 'download') + '</div>')
news = s.replace('</section>', f'<div class="wrap">{factsheet}</div></section>')

bts = section('bts', kicker('Production', '制作') + h1('Behind the scenes', '制作の舞台裏') + '<div class="prose">' +
    P('We are making the KAIJU short film in Japan, combining practical effects with CG. Production updates will be posted here and sent to newsletter subscribers.',
      '短編映画『カイジュウ』は、プラクティカルエフェクトとCGを組み合わせ、日本で制作しています。制作の最新情報は、このページとニュースレターでお知らせします。') +
    '</div>' + creature + '<p class="pagelinks">' + NEWS_BTN + '</p>')

company = section('company', kicker('Company', '会社情報') + h1('North Star Pictures', 'ノース・スター・ピクチャーズ') + '<div class="prose">' +
    P('North Star Pictures is a film production company in Japan. It is the home of KAIJU, an original series of sci-fi action horror films, beginning with The Forbidden Land and Island of Fire. The company also shoots commercials and promotional material for businesses.',
      'ノース・スター・ピクチャーズ合同会社は日本の映像制作会社です。オリジナルのSFアクションホラー『カイジュウ』シリーズを手がけています。現在、短編『禁断の地』を制作し、長編『火の島』の企画・開発を進めています。企業向けのCMやプロモーション映像の撮影も承ります。') + '</div>' +
    facts([('Name', '会社名', 'North Star Pictures', 'ノース・スター・ピクチャーズ合同会社'), ('Japanese name', '英語表記', 'ノース・スター・ピクチャーズ合同会社', 'North Star Pictures'),
           ('Location', '所在国', 'Japan', '日本'), ('Short film', '短編映画', 'KAIJU: The Forbidden Land (in production)', 'カイジュウ：禁断の地（制作中）'),
           ('Feature film', '長編映画', 'KAIJU: Island of Fire (in development)', 'カイジュウ：火の島（企画・開発中）'),
           ('YouTube', 'YouTube', '<a href="https://www.youtube.com/@NorthStarPicturesJP" target="_blank" rel="noopener">@NorthStarPicturesJP</a>', '<a href="https://www.youtube.com/@NorthStarPicturesJP" target="_blank" rel="noopener">@NorthStarPicturesJP</a>'),
           ('Instagram', 'Instagram', '<a href="https://www.instagram.com/northstarpicturesjp/" target="_blank" rel="noopener">@northstarpicturesjp</a>', '<a href="https://www.instagram.com/northstarpicturesjp/" target="_blank" rel="noopener">@northstarpicturesjp</a>')]) +
    '<div class="pagelinks">' + btn(L('/services/'), 'PRODUCTION SERVICES', '映像制作のご依頼') + btn(L('/contact/'), 'CONTACT US', 'お問い合わせ') + '</div>')

contact_sec = copy.copy(soup0.find(id='contact'))
worked = contact_sec.select_one('.worked').extract()
h = contact_sec.find('h2'); h.name = 'h1'
contact_sec.select_one('.wrap').append(frag('<div class="pagelinks">' + btn(L('/services/'), "PRODUCTION SERVICES AND OUR TEAM'S EXPERIENCE", '映像制作サービスとメンバーの実績') + '</div>'))
services = section('contact', kicker('For businesses', '企業の皆様へ') + h1('Film production and commercials', '映像制作・CM撮影') + '<div class="prose">' +
    P('North Star Pictures can shoot commercials and promotional material for your business.', 'ノース・スター・ピクチャーズでは、企業向けのCMやプロモーション映像の撮影を承ります。') +
    P('Let’s bring your creative vision to life. Tell us about your project, including your creative goals, anticipated filming locations, production timeline, and intended distribution.',
      '思い描く映像を、私たちと一緒に形にしませんか。制作の目的や作品のイメージ、撮影予定地、制作スケジュール、公開・配信の予定など、ぜひお聞かせください。') + '</div>' +
    '<div class="pagelinks">' + '<a style="font-size:clamp(15px,4.6vw,22px);color:var(--bone);text-decoration:none;border-bottom:1px solid var(--red);overflow-wrap:anywhere" href="mailto:business@northstarpictures.jp">business@northstarpictures.jp</a>' + '</div>' + str(worked))

stills_sec = copy.copy(soup0.find(id='stills')); stills_sec.find('h2').name = 'h1'
privacy = copy.copy(soup0.find(id='privacy')); privacy.find('h2').name = 'h1'
disc = copy.copy(soup0.find(id='disclaimer')); disc.find('h2').name = 'h1'
disc = str(disc)
for a, b in [('KAIJU is currently in production. The schedules', 'The KAIJU short film is in production and the feature film is in development. The schedules'),
             ('『カイジュウ』は現在制作中の作品です。', '『カイジュウ』シリーズでは、短編映画を制作中で、長編映画は企画・開発段階にあります。'),
             ('Last updated: December 9, 2026', 'Last updated: December 10, 2026'), ('最終更新日：2026年12月9日', '最終更新日：2026年12月10日')]:
    assert a in disc, a
    disc = disc.replace(a, b)
plan = copy.copy(soup0.find(id='plan')); plan.find('h2').name = 'h1'
kick = str(plan) + sec('support')

HOME_EN = ('North Star Pictures | KAIJU – Japanese Monster Films', 'Discover KAIJU, an original sci-fi action horror film series made in Japan. Explore our short and feature films, watch the teaser and follow our upcoming Kickstarter campaign.')
HOME_JA = ('ノース・スター・ピクチャーズ｜怪獣映画『カイジュウ』公式サイト', '日本ロケで挑むSFアクションホラー映画『カイジュウ』（KAIJU）。作品情報や予告映像、制作の舞台裏、短編映画の完成に向けたKickstarterキャンペーンの最新情報をお届けします。')
# path, nav key, body, (title_en, desc_en), (title_ja, desc_ja), og image, indexable
PAGES = [
 ('/', 'home', hero, HOME_EN, HOME_JA, 'og-home.jpg', True),
 ('/films/', 'films', films, ('KAIJU Films: Short and Feature | North Star Pictures', 'The two KAIJU films from North Star Pictures: the short film The Forbidden Land, in production, and the feature film Island of Fire, in development.'),
   ('『カイジュウ』作品一覧（短編・長編）｜ノース・スター・ピクチャーズ', '制作中の短編映画『カイジュウ：禁断の地』と、企画開発中の長編映画『カイジュウ：火の島』をご紹介します。'), 'og-creature.jpg', True),
 ('/films/the-forbidden-land/', 'films', short, ('KAIJU: The Forbidden Land | Short Film in Production', 'KAIJU: The Forbidden Land is a sci-fi action horror short film in production in Japan, blending practical effects and CG as soldiers face the Kaiju.'),
   ('短編映画『カイジュウ：禁断の地』（KAIJU: The Forbidden Land）制作中', '兵士たちと怪獣の激闘を描く短編映画『カイジュウ：禁断の地』。プラクティカルエフェクトとCGを組み合わせ、日本で制作中です。'), 'og-creature.jpg', True),
 ('/films/island-of-fire/', 'films', feature, ('KAIJU: Island of Fire | Feature Film in Development', 'KAIJU: Island of Fire is a Japanese monster feature film in development. A military task force searches a remote island and finds a terrifying creature.'),
   ('長編映画『カイジュウ：火の島』（KAIJU: Island of Fire）企画・開発中', '離島で消息を絶った人々を捜索する合同任務部隊を待ち受けるものとは。企画開発中の長編怪獣映画『カイジュウ：火の島』の作品情報です。'), 'og-volcano.jpg', True),
 ('/kickstarter/', 'support', kick, ('KAIJU Kickstarter, January 2027 | How to Support', 'The KAIJU Kickstarter opens in January 2027 to help complete the short film The Forbidden Land. See four ways to support it and join the newsletter.'),
   ('『カイジュウ』Kickstarter（2027年1月開始）｜応援する方法', '短編映画『カイジュウ：禁断の地』の完成に向けたKickstarterは2027年1月開始予定。応援する4つの方法とニュースレター登録をご案内します。'), 'og-creature.jpg', True),
 ('/news/', 'news', news, ('KAIJU News, Press Coverage and Press Kit', 'Dated press coverage of KAIJU: Island of Fire, a current fact sheet, press kit download and press contact for journalists.'),
   ('『カイジュウ』ニュース・メディア掲載・プレスキット', '長編映画『カイジュウ：火の島』の掲載記事、最新の作品データ、プレスキット、取材窓口をご案内します。'), 'og-teaser.jpg', True),
 ('/gallery/', 'stills', str(stills_sec), ('KAIJU Stills and Artwork | North Star Pictures', 'Stills and artwork from the KAIJU teaser and trailer: soldiers, caves, wreckage, volcanic fire and the creature.'),
   ('『カイジュウ』場面写真・アートワーク', '『カイジュウ』の予告編などから、兵士、洞窟、炎上する機体、火山、怪獣の場面写真を公開しています。'), 'og-teaser.jpg', True),
 ('/behind-the-scenes/', 'bts', bts, ('Behind the Scenes of KAIJU | North Star Pictures', 'Production updates from the KAIJU short film.'), ('『カイジュウ』制作の舞台裏', '短編映画『カイジュウ』の制作情報。'), 'og-creature.jpg', False),
 ('/company/', 'company', company, ('About North Star Pictures | Film Production in Japan', 'North Star Pictures is a film production company in Japan, maker of the KAIJU films and of commercials and promotional video for businesses.'),
   ('会社情報｜ノース・スター・ピクチャーズ合同会社', 'ノース・スター・ピクチャーズは、怪獣映画『カイジュウ』と企業向け映像を制作する日本の映像制作会社です。'), 'og-home.jpg', True),
 ('/services/', 'services', services, ('Commercial and Film Production in Japan | North Star Pictures', 'Commercials and promotional video for businesses, shot by North Star Pictures in Japan. See our team members\' individual experience and get in touch.'),
   ('CM・プロモーション映像制作｜ノース・スター・ピクチャーズ', '企業向けのCM・プロモーション映像の撮影を承ります。メンバー個人の実績とお問い合わせ先をご案内します。'), 'og-home.jpg', True),
 ('/contact/', 'contact', str(contact_sec), ('Contact North Star Pictures', 'General, business and press contact addresses for North Star Pictures.'),
   ('お問い合わせ｜ノース・スター・ピクチャーズ', '総合窓口、ビジネス、取材・報道の連絡先をご案内します。'), 'og-home.jpg', True),
 ('/privacy/', 'privacy', str(privacy), ('Privacy Policy | North Star Pictures', 'How North Star Pictures collects, uses and protects personal information on this website.'),
   ('プライバシーポリシー｜ノース・スター・ピクチャーズ', '本ウェブサイトにおける個人情報の取得、利用、管理についてご説明します。'), 'og-home.jpg', True),
 ('/disclaimer/', 'disclaimer', disc, ('Disclaimer | North Star Pictures', 'Terms on the information, links, trademarks and copyright on the North Star Pictures website.'),
   ('免責事項｜ノース・スター・ピクチャーズ', '本ウェブサイトの掲載情報、外部リンク、商標、著作権に関する免責事項です。'), 'og-home.jpg', True),
]
NAMES = {'/films/': ('Films', '作品紹介'), '/films/the-forbidden-land/': ('The Forbidden Land', '禁断の地'), '/films/island-of-fire/': ('Island of Fire', '火の島'),
         '/kickstarter/': ('Support Us', '応援する'), '/news/': ('News', 'ニュース'), '/gallery/': ('Stills & Artwork', 'ギャラリー'),
         '/behind-the-scenes/': ('Behind the Scenes', '制作の舞台裏'), '/company/': ('Company', '会社情報'), '/services/': ('Production Services', '映像制作'),
         '/contact/': ('Contact', 'お問い合わせ'), '/privacy/': ('Privacy Policy', 'プライバシーポリシー'), '/disclaimer/': ('Disclaimer', '免責事項')}
HASH = {'film': '/films/', 'stills': '/gallery/', 'news': '/news/', 'support': '/kickstarter/', 'plan': '/kickstarter/', 'signup': '/kickstarter/',
        'contact': '/contact/', 'privacy': '/privacy/', 'disclaimer': '/disclaimer/', 'teaser': '/'}

def ld(lang, path, title, desc, img):
    org, site = BASE + '/#organization', BASE + '/#website'
    short_id, feat_id = BASE + '/#movie-the-forbidden-land', BASE + '/#movie-island-of-fire'
    page = BASE + url(lang, path)
    g = [{'@type': 'Organization', '@id': org, 'name': 'North Star Pictures', 'alternateName': 'ノース・スター・ピクチャーズ', 'legalName': 'ノース・スター・ピクチャーズ合同会社',
          'url': BASE + '/', 'logo': BASE + '/logo.png', 'email': 'contact@northstarpictures.jp', 'sameAs': ['https://www.youtube.com/@NorthStarPicturesJP', 'https://www.instagram.com/northstarpicturesjp/'],
          'contactPoint': [{'@type': 'ContactPoint', 'contactType': 'press', 'email': 'press@northstarpictures.jp'}, {'@type': 'ContactPoint', 'contactType': 'sales', 'email': 'business@northstarpictures.jp'}]},
         {'@type': 'WebSite', '@id': site, 'url': BASE + '/', 'name': 'North Star Pictures', 'alternateName': 'ノース・スター・ピクチャーズ', 'publisher': {'@id': org}, 'inLanguage': ['en', 'ja']},
         {'@type': 'WebPage', '@id': page + '#webpage', 'url': page, 'name': title, 'description': desc, 'inLanguage': lang, 'isPartOf': {'@id': site}, 'primaryImageOfPage': BASE + '/' + img}]
    movie = lambda i, en, ja, p, status, extra: dict({'@type': 'Movie', '@id': i, 'name': T(en, ja, lang), 'alternateName': T(ja, en, lang), 'url': BASE + url(lang, p),
        'creativeWorkStatus': status, 'productionCompany': {'@id': org}, 'image': BASE + '/' + img}, **extra)
    if path == '/films/the-forbidden-land/':
        g.append(movie(short_id, 'KAIJU: The Forbidden Land', 'カイジュウ：禁断の地', path, 'In production', {'description': desc, 'genre': ['Science fiction', 'Action', 'Horror']})); g[2]['mainEntity'] = {'@id': short_id}
    if path == '/films/island-of-fire/':
        g.append(movie(feat_id, 'KAIJU: Island of Fire', 'カイジュウ：火の島', path, 'In development', {'description': desc})); g[2]['mainEntity'] = {'@id': feat_id}
    if path == '/':
        vid = BASE + '/#video-teaser'
        g.append({'@type': 'VideoObject', '@id': vid, 'name': T('KAIJU official teaser', '『カイジュウ』公式予告編', lang), 'description': T('The official KAIJU teaser, with subtitles in 20 languages.', '『カイジュウ』の公式予告編。20言語の字幕付き。', lang),
                  'thumbnailUrl': BASE + '/og-teaser.jpg', 'uploadDate': '2026-12-10T12:56:07+09:00', 'embedUrl': teaser_embed_url,
                  'url': page, 'publisher': {'@id': org}}); g[2]['video'] = {'@id': vid}
    return json.dumps({'@context': 'https://schema.org', '@graph': g}, ensure_ascii=False)

def chrome(path, key):
    s = copy.copy(soup0)
    header, drawer, footer, modal = s.find('header'), s.find(id='drawer'), s.find('footer'), s.find(id='tmodal')
    navmap = {'#film': '/films/', '#stills': '/gallery/', '#news': '/news/', '#support': '/kickstarter/', '#contact': '/contact/', '#top': '/', '#privacy': '/privacy/', '#disclaimer': '/disclaimer/'}
    for dl in [('/behind-the-scenes/', 'Behind the Scenes', '制作の舞台裏'), ('/company/', 'Company', '会社情報'), ('/services/', 'Production Services', '映像制作')]:
        if dl[0] == '/behind-the-scenes/': continue      # unlinked until it has real material
        drawer.find('nav').append(frag(btn(L(dl[0]), dl[1], dl[2], 'dl')))
    fl = footer.select_one('.flinks')
    for p, en, ja in [('/company/', 'Company', '会社情報'), ('/services/', 'Production Services', '映像制作')][::-1]:
        fl.insert(0, frag(btn(L(p), en, ja, '')))
    for url, name in [('https://www.instagram.com/northstarpicturesjp/', 'Instagram'), ('https://www.youtube.com/@NorthStarPicturesJP', 'YouTube')]:
        fl.append(frag(f'<a href="{url}" target="_blank" rel="noopener">{name}</a>'))
    for part in (header, drawer, footer):
        for a in part.find_all('a'):
            if a.get('href') in navmap:
                a['href'] = L(navmap[a['href']])
        for a in part.select('nav a.l'):
            if a['href'] == L({'films': '/films/', 'stills': '/gallery/', 'news': '/news/', 'support': '/kickstarter/', 'contact': '/contact/'}.get(key, '-')):
                a['aria-current'] = 'page'
    lang_div = header.select_one('.lang'); lang_div.clear()
    lang_div.append(frag(f'<a id="b-en" href="{path}" hreflang="en" lang="en">EN</a><a id="b-ja" href="/ja{path}" hreflang="ja" lang="ja">日本語</a>'))
    modal['data-lang-keep'] = '1'
    return str(header), str(drawer), str(footer), str(modal)

def localize(html, lang):
    s = frag(html)
    for n in s.find_all(attrs={'data-en': True}):
        if n.get('data-' + lang):
            n.clear(); n.append(frag(n['data-' + lang]))
    if lang == 'ja':
        for n in s.find_all(attrs={'data-ja-omit': True}):
            n.decompose()           # Japanese page leaves this field out
    for n in s.find_all(True):
        if lang == 'ja':
            for src, dst in (('data-alt-ja', 'alt'), ('data-aria-ja', 'aria-label'), ('data-title-ja', 'title')):
                if n.get(src): n[dst] = n[src]
            if n.get('alt') in ALT: n['alt'] = ALT[n['alt']]
            if n.get('aria-label') in ALT: n['aria-label'] = ALT[n['aria-label']]
        if n.get('data-href-' + lang): n['href'] = n['data-href-' + lang]
        for k in [k for k in n.attrs if k.startswith(('data-en', 'data-ja', 'data-href-', 'data-alt-', 'data-aria-', 'data-title-', 'data-lang-', 'data-ja-omit'))]:
            del n[k]
    out = str(s)
    out = re.sub(r'@@(/[^@]*)@@', lambda m: url(lang, m.group(1)), out).replace('@@lang@@', lang)
    out = re.sub(r'(src=")(?!https?:|/|about:|data:)([^"]+\.(?:jpg|svg|png))"', r'\1/\2"', out)
    return out

ALT = {
 'Two soldiers with headlamps in a narrow rock passage': '狭い岩の通路を進む、ヘッドランプを着けた二人の兵士',
 'KAIJU creature concept art': '怪獣のコンセプトアート', 'KAIJU creature concept art ': '怪獣のコンセプトアート',
 'Soldiers advancing through smoke, from the teaser': '煙の中を進む兵士たち（予告編より）',
 'The Kaiju breathing fire over a burning city, from the teaser': '炎上する街で火を吐く怪獣（予告編より）',
 'A soldier in night vision among jagged rocks, from the teaser': '切り立った岩場にいる、暗視装置を着けた兵士（予告編より）',
 'A burning C-130 wreck on the ridge, from the teaser': '尾根で燃えるC-130の残骸（予告編より）',
 'A rescue worker lying on the sand, from the teaser': '砂の上に倒れた救助隊員（予告編より）',
 'A soldier shouting behind his rifle, from the trailer': '銃を構えて叫ぶ兵士（予告編より）',
 'A wounded soldier crawling out of the water at dusk, from the trailer': '夕暮れの水辺から這い上がる負傷兵（予告編より）',
 'A soldier in a night-vision helmet with mud on his face, from the trailer': '泥だらけの顔で、暗視装置付きのヘルメットをかぶった兵士（予告編より）',
 'A soldier crouched behind a tree in the forest, from the trailer': '森の木陰に身を潜める兵士（予告編より）',
 'A burning aircraft going down through the smoke, from the teaser': '炎を上げ、煙の中を墜落していく航空機（予告編より）',
 'Soldiers moving through a cave entrance': '洞窟の入口を進む兵士たち',
 'Concept render of the KAIJU creature standing over a person for scale': '人物とのサイズ比較を示す怪獣のコンセプトCG',
 'Osprey flying over the island': '島の上空を飛ぶオスプレイ', 'KAIJU': 'カイジュウ',
 'KAIJU on IMDb': 'IMDbで『カイジュウ』を見る', 'KAIJU teaser': '『カイジュウ』予告編', 'Menu': 'メニュー', 'Main': 'メインメニュー', 'Language': '言語',
}

# image sizes (prevents layout shift)
from PIL import Image
def sizes(html):
    s = frag(html)
    for i in s.find_all('img'):
        f = OUT / i.get('src', '').lstrip('/')
        if f.suffix == '.jpg' and f.exists() and not i.get('width'):
            i['width'], i['height'] = map(str, Image.open(f).size)
    return str(s)

# The flyer QR (/#signup) and /newsletter/ go straight to the signup page in the visitor's language
# Only the flyer QR uses /#signup, so Google Analytics can count those scans
QR_TAG = '?utm_source=flyer&utm_medium=qr&utm_campaign=comiccon2026'
def newsletter_js(lang, query=''):
    test = 'true' if lang == 'ja' else "(function(){var s=null;try{s=localStorage.getItem('nsp-lang')}catch(e){}return s==='ja'||(!s&&(navigator.language||'').toLowerCase().indexOf('ja')===0)})()"
    return f"location.replace(({test}?'{_nl}':'{_nl}-en')+'{query}');"

def redirect_script(path, lang):
    r = ''
    if path == '/':
        pre = '/ja' if lang == 'ja' else ''
        r = "var h=location.hash.slice(1);if(h==='signup'){" + newsletter_js(lang, QR_TAG) + "return}"
        r += f"var m={json.dumps(HASH)};if(m.hasOwnProperty(h)){{location.replace('{pre}'+m[h]);return}}"
    if lang == 'en':
        r += ("var s=null;try{s=localStorage.getItem('nsp-lang')}catch(e){}"
              f"if(s==='ja'||(!s&&(navigator.language||'').toLowerCase().indexOf('ja')===0))location.replace('/ja{path}'+location.search+location.hash);")
    return f'<script>(function(){{{r}}})();</script>' if r else ''

FONTS = ''.join(str(l) for l in soup0.find_all('link'))
indexable = []
for path, key, body, en, ja, img, index in PAGES:
    if index: indexable.append(path)
    header, drawer, footer, modal = chrome(path, key)
    for lang in ('en', 'ja'):
        title, desc = ja if lang == 'ja' else en
        e = lambda t: t.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')
        page = BASE + url(lang, path)
        noindex = '<meta name="robots" content="noindex">' if (STAGING or not index) else '<meta name="robots" content="max-image-preview:large">'
        head = f'''<head>
<meta charset="utf-8">
<script async src="https://www.googletagmanager.com/gtag/js?id=G-4W6HLNF41G"></script>
<script>{GA}</script>
{redirect_script(path, lang)}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{noindex}
<link rel="canonical" href="{page}">
<link rel="alternate" hreflang="en" href="{BASE + path}">
<link rel="alternate" hreflang="ja" href="{BASE}/ja{path}">
<link rel="alternate" hreflang="x-default" href="{BASE + path}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{T('North Star Pictures', 'ノース・スター・ピクチャーズ', lang)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{page}">
<meta property="og:image" content="{BASE}/{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{T('en_US', 'ja_JP', lang)}">
<meta property="og:locale:alternate" content="{T('ja_JP', 'en_US', lang)}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/logo.png" type="image/png">
{FONTS.replace('rel="stylesheet"', """rel="stylesheet" media="print" onload="this.media='all'" """)}
<link rel="stylesheet" href="/site.css?v={V["site.css"]}">
<script type="application/ld+json">{ld(lang, path, title, desc, img)}</script>
</head>'''
        header_l = localize(header, lang).replace(f'id="b-{lang}"', f'aria-current="true" id="b-{lang}"')
        main = sizes(localize(body, lang))
        if path == '/':
            main = main.replace('<h1>', f'<h1 aria-label="{T("KAIJU", "カイジュウ", lang)}">', 1)
            hidden = 'ja-t' if lang == 'en' else 'en-t'
            h = frag(main); x = h.select_one('h1 .' + hidden); x and x.decompose(); main = str(h)
            c0 = frag(main); cv = c0.find('canvas'); cv and cv.decompose(); main = str(c0)
        film = {'/films/the-forbidden-land/': ' data-film="the-forbidden-land"', '/films/island-of-fire/': ' data-film="island-of-fire"'}.get(path, '')
        cls = '' if path == '/' else ' class="sub"'
        doc = (f'<!DOCTYPE html>\n<html lang="{lang}">\n{head}\n<body{cls}{film}>\n<div class="grain" aria-hidden="true"></div>\n'
               f'{header_l}\n{localize(drawer, lang)}\n<main id="top">\n{main}\n</main>\n{localize(footer, lang)}\n{localize(modal, lang)}\n'
               f'<script src="/site.js?v={V["site.js"]}"></script>\n</body>\n</html>\n')
        f = OUT / url(lang, path).lstrip('/') / 'index.html'
        f.parent.mkdir(parents=True, exist_ok=True); f.write_text(doc)

# ---------- legacy addresses (GitHub Pages has no server-side 301) ----------
LEGACY = {'home': '/', 'clients': '/services/', 'studio': '/company/', 'about': '/company/', 'support': '/kickstarter/', 'support-us': '/kickstarter/',
          'stills': '/gallery/', 'film': '/films/'}
for old, new in LEGACY.items():
    (OUT / old).mkdir(exist_ok=True)
    (OUT / old / 'index.html').write_text(f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><title>Moved</title><link rel="canonical" href="{BASE}{new}"><meta http-equiv="refresh" content="0; url={new}"></head><body><a href="{new}">This page has moved.</a></body></html>\n')
(OUT / 'newsletter').mkdir(exist_ok=True)
(OUT / 'newsletter' / 'index.html').write_text(f'<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8"><meta name="robots" content="noindex"><title>Newsletter</title><script>{newsletter_js("en")}</script></head><body><a href="{_nl}-en">Sign up for the newsletter</a> / <a href="{_nl}" lang="ja">ニュースレターに登録</a></body></html>\n')
nf = (SRC / '404.html').read_text()
nf = re.sub(r'var map=\{.*?\};', "var map={news:'/news/',film:'/films/',films:'/films/',stills:'/gallery/',gallery:'/gallery/',contact:'/contact/',support:'/kickstarter/','support-us':'/kickstarter/',newsletter:'/kickstarter/',clients:'/services/',studio:'/company/',about:'/company/',privacy:'/privacy/',disclaimer:'/disclaimer/'};", nf)
nf = nf.replace("to='/#'+map[p[i]]", 'to=map[p[i]]').replace('<title>', '<meta name="robots" content="noindex">\n<title>')
(OUT / '404.html').write_text(nf)

# ---------- sitemap, robots ----------
# lastmod moves only when a page's HTML differs from the last commit
_sm = OUT / 'sitemap.xml'
_old = dict(re.findall(r'<loc>(.*?)</loc><lastmod>(.*?)</lastmod>', _sm.read_text())) if _sm.exists() else {}
_today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date().isoformat()
def lastmod(u):
    f = u.lstrip('/') + 'index.html'
    same = subprocess.run(['git', '-C', str(OUT), 'diff', '--quiet', 'HEAD', '--', f]).returncode == 0
    return _old[BASE + u] if same and BASE + u in _old else _today
x = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
for path in indexable:
    for lang in ('en', 'ja'):
        alts = ''.join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{BASE}{p}"/>' for l, p in (('en', path), ('ja', '/ja' + path), ('x-default', path)))
        x.append(f'<url><loc>{BASE}{url(lang, path)}</loc><lastmod>{lastmod(url(lang, path))}</lastmod>{alts}</url>')
(OUT / 'sitemap.xml').write_text('\n'.join(x + ['</urlset>']) + '\n')
robots = 'User-agent: *\nDisallow: /\n' if STAGING else f'''# All public pages are open to search crawlers, including AI search.
User-agent: Googlebot
User-agent: Bingbot
User-agent: OAI-SearchBot
User-agent: PerplexityBot
Allow: /

# Everyone else, including AI training crawlers, is allowed too (unchanged from before).
# To opt out of training without leaving search, add a "Disallow: /" group for
# GPTBot, Google-Extended and CCBot.
User-agent: *
Allow: /

Sitemap: {BASE}/sitemap.xml
'''
(OUT / 'robots.txt').write_text(robots)
print('built', len(PAGES) * 2, 'pages;', len(indexable) * 2, 'in sitemap')
