import re, os, html
os.chdir(os.path.dirname(os.path.abspath(__file__)))
BP = 960
FORM = 'https://docs.google.com/forms/d/e/1FAIpQLSdV2-E2YteqzdCNkF99YDuRffNlWEpdek1MivJMex-iblThvQ/viewform?usp=dialog'
NOTION = {
    '@NOTION_TOP@': 'https://www.notion.so/2b10b8956056814e875ddb38864610da',
    '@NOTION_ODAN@': 'https://www.notion.so/3f40b8956056810fb13fd7915db612ed',
    '@NOTION_K@': 'https://www.notion.so/3f40b8956056810db0e4e74872b8413f',
    '@NOTION_ITEMS@': 'https://www.notion.so/2b10b895605681329daef6db4baa827b',
    '@NOTION_VIDEO@': 'https://www.notion.so/3f40b89560568088acbbee4978316247',
    '@NOTION_MANGA@': 'https://www.notion.so/3f40b89560568023b745f3cdfbc95b29',
}
base = open('base.css').read()
ROOT = re.search(r':root\{[^}]*\}', base).group(0)
PGCSS = open('pg.css').read()
PGM = open('pgm.css').read()
MOBG = open('m/mobile.css').read().replace('width:560px!important', 'width:100%!important')


def split_rules(css):
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    out = []; i = 0
    while True:
        j = css.find('{', i)
        if j < 0: break
        k = css.find('}', j)
        sel = css[i:j].strip(); body = css[j + 1:k]
        if sel: out.append((sel, body))
        i = k + 1
    return out


def scope(css, fid):
    res = []
    for sel, body in split_rules(css):
        if sel.startswith('@'): continue
        parts = []
        for s in sel.split(','):
            s = s.strip()
            if not s: continue
            if s == 'html': continue
            if s == ':root': parts.append(f'#{fid}'); continue
            s = re.sub(r'^body\s*>\s*', '', s)
            if s == 'body': parts.append(f'#{fid}'); continue
            if s == '*': parts.append(f'#{fid} *'); continue
            parts.append(f'#{fid} {s}')
        if parts: res.append(','.join(parts) + '{' + body + '}')
    return '\n'.join(res)


def load(f):
    p = f + '.html' if os.path.exists(f + '.html') else f'o/{f}.html'
    return open(p).read()


SOFT = {
 '#c8361c':'#b4594b','#e0561b':'#cf7c4e','#2f7d3a':'#4e8a5c','#2e8b57':'#5b9a76','#3f6b45':'#56795c',
 '#c2362b':'#b55a4f','#f6a04d':'#efb486','#f08a3c':'#eaa676','#d9822b':'#d39c66','#6b3fa0':'#7d67a2',
 '#8a6d00':'#987f43','#2f6688':'#4f7a95','#f2c14e':'#efd08e','#e57a5c':'#e09c86','#c4302b':'#b55a4f',
 '#c28a00':'#b4944f','#1d6f42':'#3f7d5a','#f3c7a8':'#efd9c8','#ffe08a':'#f3e2ad','#5c4900':'#6a5a2c',
 '#5a4500':'#665632','#f1b9a6':'#ecd0c5','#a9d3ae':'#bcd8bf','#7a5230':'#7f6248','#b0582a':'#ad7556',
 '#c8361c33':'#b4594b33','#e9a59f':'#e6c0bb','#d7261e':'#c0584d','#e98a5f':'#e5a585','#f6c84c':'#efd08e',
 '#5aa864':'#79b07f','#e0561b33':'#cf7c4e33'}
def soften(s):
    import re as _re
    return _re.sub(r'#[0-9a-fA-F]{6}\b', lambda m: SOFT.get(m.group(0).lower(), m.group(0)), s)

def render(cfg):
    desk, mob, sections, toc = [], [], [], []
    cur = None
    first = False
    T = cfg.get('tf', {})
    for it in cfg['items']:
        if it[0] == 'step':
            _, n, full, short = it
            toc.append(f'<a href="#step{n}"><span>{n}</span>{short}</a>')
            sections.append(f'<div class="pg-step" id="step{n}"><span class="pg-no">{n}</span><div><small>STEP {n}</small><b>{full}</b></div></div>')
            cur = n
            first = True
            continue
        if it[0] == 'band':  # unnumbered band
            _, bid, title, short, mark = it
            toc.append(f'<a href="#{bid}"><span>{mark}</span>{short}</a>')
            sections.append(f'<div class="pg-step pg-band" id="{bid}"><span class="pg-no">{mark}</span><div><b>{title}</b></div></div>')
            cur = None
            continue
        # ('sec', sid, title, cap, figs, opts)
        _, sid, title, cap, figs, opts = it
        if opts.get('toc'):
            lab, mark = opts['toc']
            toc.append(f'<a href="#{sid}"><span>{mark}</span>{lab}</a>')
        figs_html = ''
        for fs in figs:
            f, mode = (fs if isinstance(fs, tuple) else (fs, ''))
            fid = 'x' + f
            s = load(f)
            st = ''.join(re.findall(r'<style>(.*?)</style>', s, flags=re.S))
            if 'base.css' in s:
                desk.append(scope(base.replace(ROOT, ''), fid))
            desk.append(scope(st, fid))
            mc = MOBG + ('\n' + open(f'm/{f}.css').read() if os.path.exists(f'm/{f}.css') else '')
            mob.append(scope(mc, fid))
            body = re.search(r'<body>(.*)</body>', s, flags=re.S).group(1)
            if f in T: body = T[f](body)
            for k, v in NOTION.items(): body = body.replace(k, v)
            cls = {'desk': ' pg-desk', 'mob': ' pg-mob'}.get(mode, '')
            figs_html += f'<div class="pg-fig{cls}" id="{fid}">{body}</div>'
        tag = f'<span class="pg-tagst">STEP {cur}</span>' if (cur and not opts.get('notag') and not first) else ''
        first = False
        back = cfg.get('back')
        bk = '' if (opts.get('noback') or not back) else f'<a class="pg-back" href="{back[0]}">{back[1]}</a>'
        h2 = f'<h2>{title}</h2>' if title else ''
        cp = f'<p class="pg-cap">{html.escape(cap)}</p>' if cap else ''
        if opts.get('fold'):
            sections.append(f'<section class="pg-sec pg-foldsec" id="{sid}"><details class="pg-fold"><summary><span class="pg-fs">{title}</span><span class="pg-fh">開く</span></summary>{cp}{figs_html}</details></section>')
        else:
            sections.append(f'<section class="pg-sec" id="{sid}">{tag}{h2}{cp}{figs_html}{bk}</section>')
    th = cfg['theme']
    css = f':root{{--th:{th[0]};--th2:{th[1]};--th3:{th[2]}}}\n' + PGCSS + cfg.get('css', '')
    css += '.pg-mob{display:none}\n.pg-band .pg-no{font-size:20px}\n.pg-nav{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:8px}.pg-nav a{color:#fff;text-decoration:none;font-size:13px;font-weight:700;border:1px solid rgba(255,255,255,.6);border-radius:999px;padding:1px 10px}.pg-nav a.on{background:#fff;color:var(--th)}\n'
    css += ''.join(desk)
    m = PGM.replace('/*MOB*/', ''.join(mob) + '\n.pg-desk{display:none!important}.pg-mob{display:block!important}\n.pg-fig .sub{font-size:16px!important;margin-bottom:10px!important}\n' + cfg.get('mcss', ''))
    nav = ''.join(f'<a href="{h}"{" class=on" if h == cfg["file"] else ""}>{l}</a>' for h, l in [('index.html', '実施SOP（K式）'), ('psp.html', '農場プロファイルの読み方')])
    page = f'''<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{cfg['title']}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;700;900&display=swap" rel="stylesheet">
<style>
{ROOT}
{css}
{m}
</style></head><body>
<header class="pg-top"><div class="pg-in"><nav class="pg-nav">{nav}</nav>{cfg['header']}</div></header>
<nav class="pg-toc"><div class="pg-wrap">{''.join(toc)}</div></nav>
{''.join(sections)}
<p class="pg-foot">{cfg.get('foot', '© BRDC Frontiers プロファイルセンター')}</p>
</body></html>'''
    page = soften(page)
    open('../site/' + cfg['file'], 'w').write(page)
    return len(page)


def sec(sid, title, cap, figs, **opts):
    return ('sec', sid, title, cap, figs, opts)


CYC = '''<div class="mcyc"><div style="--c:#e0561b">📊 <b>農場プロファイル</b><small>農場全体を広く見る</small></div><i>▼</i><div style="--c:#c28a00;background:#fdf5dc">🔍 <b>Check！</b><small>SeFレポートで問題発見</small></div><i>▼</i><div style="--c:#2f6688;background:#e6eef3">🔬 <b>Add-on解析</b><small>原因を深く調べる</small></div><i>▼</i><div style="--c:#2f7d3a;background:#eaf5eb">🛠️ <b>Act</b><small>対策を決めて実行</small></div><i>▼</i><div style="--c:#6b3fa0">🔁 <b>Re-profile</b><small>対策した段階を測り直す</small></div><i class="up">↺ 農場プロファイルにもどって、くり返す</i></div>'''


def tf_g6(b):
    return b.replace('<svg viewBox="0 0 944 560"', CYC + '<svg class="dcyc" viewBox="0 0 944 560"')


def tf_g4_form(b):
    return b.replace('<div class="bot">このあとは、選んだルートのSOPページへ ▶</div>', f'<div class="bot"><a class="pg-btn" href="{FORM}" target="_blank" rel="noopener">📝 申請フォームを開く</a></div>')


def tf_g4_index(b):
    return b.replace('<div class="bot">このあとは、選んだルートのSOPページへ ▶</div>', f'<div class="bot"><a class="pg-btn" href="{FORM}" target="_blank" rel="noopener">📝 申請フォームを開く</a><div class="pg-after">このあとは、選んだルートのSOPへ：<a href="odan.html">横断パッケージ ›</a>　<a href="k-shiki.html">蓄積型（K式） ›</a></div></div>')


def tf_g2(b):
    import re as _re
    def wrap(m):
        div=m.group(0)
        if '横断パッケージ' in div: href='odan.html'
        elif 'K式' in div: href='k-shiki.html'
        else: return div
        div=div.replace('<small>',' ›<small>',1)
        return f'<a class="resl" href="{href}" xmlns="http://www.w3.org/1999/xhtml">'+div+'</a>'
    return _re.sub(r'<div class="res"[^>]*>.*?</div>', wrap, b)


def flow_links(steps, figid, side=None):
    def tf(body):
        def rep(m):
            n = int(m.group(2))
            lab = steps[n - 1][3]
            return f'<a class="stl" href="#step{n}">' + m.group(0).replace('</small></div></div>', f'</small><em class="go">{lab} ›</em></div></div>') + '</a>'
        body = re.sub(r'<div class="st( \w+)?"><div class="n">(\d)</div><div>.*?</small></div></div>', rep, body)
        if side: body = body.replace(side[0], side[1])
        return body
    return tf


FLOWCSS = lambda fid: f'''
#{fid} a.stl{{display:block;text-decoration:none;color:inherit;border-radius:14px;transition:transform .12s, box-shadow .12s}}
#{fid} a.stl:hover .st,#{fid} a.stl:focus .st{{box-shadow:0 0 0 3px #ffe08a;transform:translateY(-1px)}}
#{fid} .go{{display:table;margin-top:5px;font-style:normal;font-size:14px;font-weight:900;color:#fff;background:var(--th);border-radius:999px;padding:1px 12px}}
#{fid} .st.end .go{{background:#c2362b}}
#{fid} .st.res .go{{background:#1c2622}}
#{fid} .side a{{color:#5c4900;font-weight:900;text-decoration:underline}}
'''
COMMON_G = '''
.pg-top p.pg-orig{font-size:13px;opacity:.85;margin-top:6px}

.pg-fig > .w{width:100%!important;max-width:1000px}

.pg-btn{display:block!important;width:max-content;max-width:100%;margin:6px auto 0;background:#d42a1e!important;color:#fff!important;text-decoration:none;font-weight:900!important;font-size:clamp(20px,4.6vw,28px)!important;border-radius:999px;padding:16px 44px!important;box-shadow:0 5px 0 #8f1a10,0 8px 18px rgba(212,42,30,.35);animation:pgpulse 2.4s ease-in-out infinite}
.pg-btn:hover{transform:translateY(-2px)}
.pg-btn::after{content:" ›"}
@keyframes pgpulse{0%,100%{box-shadow:0 5px 0 #8f1a10,0 8px 18px rgba(212,42,30,.35)}50%{box-shadow:0 5px 0 #8f1a10,0 8px 28px rgba(212,42,30,.6)}}
.pg-lead a.pg-cta{background:#d42a1e!important;color:#fff!important;font-size:18px!important;padding:10px 20px!important;box-shadow:0 3px 0 #8f1a10;border:2px solid #fff}
@media (prefers-reduced-motion:reduce){.pg-btn{animation:none}}
@media (max-width:960px){.pg-btn{white-space:nowrap;font-size:21px!important;padding:14px 26px!important}}

#xg4 .n{display:none!important}
#xg4 .bot{background:none!important}
.pg-after{margin-top:8px;font-size:15px;font-weight:700;color:#5d6a64}.pg-after a{color:#c8361c;font-weight:900}
'''

# ---------------- 統合ページ（K式に一本化、横断式の要素を取り込み） ----------------
KSTEPS=[(1,'申請フォームで申請','申請','申請のしかたへ'),
(2,'配置図を修正して、Zoneを登録','Zone登録','配置図とZoneの説明へ'),
(3,'キット（コンテナ）が届く','キット','キットの中身へ'),
(4,'期限までに（または実施日に）、採材・撮影','採材・撮影','採材と撮影へ'),
(5,'終わりにする（先生が判断）','終わりにする','目安の頭数へ'),
(6,'冷凍便で発送とアップロード','発送','発送とアップロードへ'),
(7,'結果レポートが返ってくる','結果','結果の見かたへ')]
KF={1:[('g4','申請のしかた','Googleアカウントを用意 → 農場のGoogle Map情報 → 申請フォームで申請（方式は「K式」）→ 共有フォルダのアドレスがメールで届く',['g4','o_gmap'],{})],
2:[('haichi_k','配置図の修正（記入例）','センターが番号をふった配置図を確認し、表に牛舎の詳細を書きます',None,{}),('fig3b','Zoneの登録','分娩60日前からの母牛と、135日齢までの子牛がいる場所を登録',None,{}),('fig3a','解説：Zoneとは','牛の段階・収容方法・空間と換気・飼料と哺乳の4つが同じ場所が1つのZone',None,{'fold':1}),('o_kmail','センターへの連絡','1日でまとめるときは実施日を。採材頭数が増える場合はその頭数も',None,{})],
3:[('fig4','キットの中身','NPS採取用チューブ24本（緑15・橙6・赤3）と糞便用チューブ5本。0〜45・46〜90・91〜135日齢を各5頭',None,{})],
4:[('o_kvideo','実践ガイド動画','はじめての方は、先に動画で実施のコツを確認',None,{}),('fig5','牛1頭ずつ：個体の撮り方','スマホは縦・1頭1本：チューブ → 胸囲（声）→ Zone名（声）→ 耳標 → 顔 → 横 → 後ろ',None,{}),('fig10','NPSの採り方','下・斜め内側へ入れ、咽頭壁で10回まわす。スワブごと立てたまま冷凍庫へ（家庭用冷凍庫でOK）',None,{}),('fig8','Zoneの撮影','時間のあるときに。先にCO2センサーを置いてボタンを押す → スマホは横・1Zone 1本・止めずに',None,{}),('fig9','見本：Zoneカードの例','牛房サイズを書いて、撮るところを番号順に',None,{'fold':1}),('fig7','農場の聞き取り','時間のあるときに。紙に手書きして写真、またはPDFに直接入力。どちらでもOK',['fig7','o_sheetlink'],{})],
5:[('o_kend','終わりにする目安','目安の数が集まったら、または期限が来たら終わり（獣医師が判断）',None,{}),('fig11','解説：なぜ、この頭数なの？','',None,{'fold':1})],
6:[('fig12','検体の保存と発送','採材したらスワブごと冷凍（家庭用冷凍庫でOK）→ ある程度集まったら保冷袋（アルミ製）へ → 発送表を貼って冷凍便',None,{}),('fig6','共有フォルダとアップロード','アップロードは後日まとめてOK。発送したらセンターにメール。個体の動画は牛の日齢のフォルダへ',None,{})],
7:[('g5','プロファイル結果','１か月以内に返送。獣医師向けの「SeF生データ」と、農家さん向けの「SeFレポート」',['g5','o_report'],{}),('g6','解説：Add-on解析で「Act」まで','問題が見えたところだけを深く調べ、対策につなげて、効果まで確かめる',None,{'fold':1}),('g7','解説：Add-on解析　お悩み別メニュー','SeFレポートの提案を見て、センターへメールでご相談ください',None,{'fold':1})]}
items=[sec('s-apply','申請はこちらから','',['o_apply'],noback=True,toc=('申請','📝')),
       sec('s-media','説明動画・説明漫画','はじめての方は、まずこちらで全体をつかんでください',['o_media'],noback=True,toc=('動画・漫画','🎬')),
       sec('s-ways','2つの進め方','診療のついでに少しずつためても、実施日を決めて1日でまとめても、集めるデータと結果は同じです',['g1','o_ways'],noback=True,toc=('進め方','🔀')),
       sec('s-fig2k','K式の流れ','各ステップを押すと、その説明へ移動します',['fig2k'],toc=('流れ','▶'))]
for n,full,short,_ in KSTEPS:
    items.append(('step',n,full,short))
    for f,t,c,figs,o in KF[n]:
        items.append(sec('s-'+f,t,c,figs or [f],**o))
items.append(('band','detail','詳細SOP（困ったときに）','詳細SOP','📖'))
items.append(sec('s-detail','','',['o_kdetail'],notag=True))
items.append(sec('s-open','','',['o_open'],toc=('オープン化','ⓘ'),notag=True))
def tf_fig5(body):
    body=body.replace('<div class="bb">\n <div class="pre">','<div class="bb">\n <div class="pgh">🎬 動画を撮る前に</div>\n <div class="pre"><span class="lab">NPSを採る牛</span>',1)
    body=body.replace(' <div class="chain">',' <div class="pgh">📹 動画の中で撮る順番</div>\n <div class="chain">',1)
    return body
def tf_g4_k(b):
    return b.replace('<div class="bot">このあとは、STEP 2へ ▶</div>', f'<div class="bot"><a class="pg-btn" href="{FORM}" target="_blank" rel="noopener">📝 申請フォームを開く</a><div class="pg-after">このあとは、<a href="#step2">STEP 2 配置図とZone登録 ›</a></div></div>')
FOLDCSS='''.pg-foldsec{padding-top:10px!important;padding-bottom:10px!important}
details.pg-fold>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:10px;font-weight:900;font-size:19px;color:#3f6b45}
details.pg-fold>summary::-webkit-details-marker{display:none}
details.pg-fold>summary::before{content:"▶";font-size:13px;transition:transform .15s}
details.pg-fold[open]>summary::before{transform:rotate(90deg)}
.pg-fh{margin-left:auto;font-size:13px;border:1px solid #cfe0cf;border-radius:999px;padding:1px 10px;color:#56795c;background:#f4f8f3}
details.pg-fold[open] .pg-fh{display:none}
details.pg-fold[open]>summary{margin-bottom:6px}
'''
INDEX=dict(file='index.html',title='農場プロファイル実施SOP（K式）｜BRDC Frontiers',theme=('#3f6b45','#e8f0e7','#cfe0cf'),
 header='<span class="pg-tag">BRDC Frontiers</span><h1>📊 農場プロファイル実施SOP<br><span style="font-size:.62em">診療・農場フロー蓄積型パッケージ（K式）</span></h1><p>期限（約1か月）までに、日々の診療のついでに少しずつ。実施日を決めて1日でまとめてもOK。</p><p class="pg-orig">※「K式」は、臨床獣医師のK先生の方式にヒントを得た呼び名です。2026年12月から、農場プロファイルはK式に一本化しました（横断パッケージの「1日でまとめて」の進め方も、K式の中で選べます）。</p><div class="pg-lead"><a class="pg-cta" href="'+FORM+'" target="_blank" rel="noopener">📝 申請フォームを開く</a><a href="#s-ways">2つの進め方 ▶</a><a href="#s-fig2k">流れ ▶</a><a href="https://youtu.be/no0Gnvm21ps?si=VB3FtnRJIXhM50e8" target="_blank" rel="noopener">▶ 実践ガイド動画</a><a href="#step7">📊 結果の見かた</a><a href="K式_実施ガイド_A4印刷用.pdf">🖨 印刷用PDF（A4）</a><a href="K式_キット同梱ガイド_A4.pdf">🧰 キット同梱ガイド（PDF）</a></div>',
 items=items,back=('#s-fig2k','▲ 流れにもどる'),
 tf={'fig2k':flow_links(KSTEPS,'xfig2k',('<div class="side">時間のあるときに：Zoneの撮影・聞き取りシート</div>','<div class="side">時間のあるときに：<a href="#s-fig8">Zoneの撮影 ›</a>・<a href="#s-fig7">聞き取りシート ›</a></div>')),'g4':tf_g4_k,'g6':tf_g6,'fig5':tf_fig5},
 css=FLOWCSS('xfig2k')+COMMON_G+FOLDCSS+'#xg6 .lead{display:none}#xg6 .mcyc{display:none}\n#xg1 .h1,#xg1 .lead{display:none}#xg1 .sh{display:block!important}#xg1 .sec{border:2px solid #cfe0cf!important}#xg1 .sh{background:#56795c!important}\n#xg1 + #xo_ways{margin-top:12px}\n.pg-top h1 span{display:inline-block;margin-top:4px}\n',
 foot='© BRDC Frontiers プロファイルセンター')

def redirect(file, title, anchor, msg):
    url='index.html'+anchor
    page=f"""<!doctype html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta http-equiv="refresh" content="0; url={url}"><link rel="canonical" href="{url}">
<style>body{{font-family:"Noto Sans JP",sans-serif;max-width:640px;margin:48px auto;padding:0 16px;line-height:1.8;color:#1c2622}}a{{color:#3f6b45;font-weight:900}}</style></head>
<body><p>{msg}</p><p><a href="{url}">農場プロファイル実施SOP（K式）へ移動する ›</a></p></body></html>"""
    open('../site/'+file,'w').write(page)
    return len(page)

if __name__ == '__main__':
    print(INDEX['file'], render(INDEX))
    print('odan.html', redirect('odan.html','横断パッケージ（終了）｜農場プロファイル','#s-ways','横断パッケージは終了し、農場プロファイルはK式に一本化しました。実施日を決めて1日でまとめる進め方は、K式の中で選べます。'))
    print('k-shiki.html', redirect('k-shiki.html','蓄積型（K式）｜農場プロファイル','','K式の実施SOPは、目次ページに統合しました。'))
