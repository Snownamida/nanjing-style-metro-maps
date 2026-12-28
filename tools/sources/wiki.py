#!/usr/bin/env python3
"""查站名译名和换乘依据（维基数据、维基百科）。

  wiki.py names <语言> <条目名文件> [输出.json]     每行一个当地语言的条目名 → 中文维基条目名、中英文标签
  wiki.py text <站点> <条目名> [条目名 …]           打印条目源码，例如 wiki.py text zh.wikipedia.org 御堂筋線
  wiki.py transfers <语言> <条目名> <关键词，用 | 隔开>    车站条目里提到换乘、又含关键词的句子（ja、ko、zh、en、fr、de）

一次最多查 45 个条目，中间停几秒；遇到 429 会等。中文条目名往往是繁体，转简体后要逐条看（“阪”会被转成“坂”）。
"""
import json, re, sys, time, urllib.parse, urllib.request


def api(host, **p):
    u = f'https://{host}/w/api.php?' + urllib.parse.urlencode(dict(p, format='json', formatversion=2))
    for _ in range(5):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'metro-map-check/1.0'}), timeout=60))
        except Exception as e: print(f'  {host}：{e}，25 秒后再试', file=sys.stderr); time.sleep(25)
    sys.exit('一直没有响应，过一会儿再试')


def text(host, titles):
    for p in api(host, action='query', prop='revisions', rvprop='content', rvslots='main', redirects=1, titles='|'.join(titles))['query']['pages']:
        yield p['title'], p['revisions'][0]['slots']['main']['content'] if 'revisions' in p else None


def names(lang, path, out=None):
    ts = [t.strip() for t in open(path) if t.strip()]; res = {}
    for i in range(0, len(ts), 45):
        d = api('www.wikidata.org', action='wbgetentities', sites=f'{lang}wiki', titles='|'.join(ts[i:i + 45]), props='labels|sitelinks', languages='zh-cn|zh-hans|zh|en', sitefilter=f'{lang}wiki|zhwiki', redirects='yes')
        for q, e in d['entities'].items():
            if 'sitelinks' not in e or f'{lang}wiki' not in e['sitelinks']: print('没找到', e.get('title')); continue
            L = {k: v['value'] for k, v in e['labels'].items()}; res[e['sitelinks'][f'{lang}wiki']['title']] = dict(q=q, zhwiki=e['sitelinks'].get('zhwiki', {}).get('title'), zh=L.get('zh-cn') or L.get('zh-hans') or L.get('zh'), en=L.get('en'))
        time.sleep(3)
    for k, v in res.items(): print(k, '→', v['zhwiki'] or '（无中文条目）', '|', v['zh'], '|', v['en'])
    if out: json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1)


WORD = dict(ja='乗換|乗り換|連絡運輸|同一駅|接続', ko='환승|갈아', zh='换乘|換乘|轉乘|转乘', en='transfer|interchange|change', fr='correspondance', de='umsteig|Umstieg')


def transfers(lang, title, words):
    for t, s in text(f'{lang}.wikipedia.org', [title]):
        if s is None: print('没有条目', t); continue
        s = re.sub(r'<ref.*?(/>|</ref>)', '', s, flags=re.S); s = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]', r'\1', s)
        for x in re.split(r'[。\n]|(?<=[a-z다])\. ', s):
            if re.search(WORD[lang], x, re.I) and re.search(words, x): print('-', x.strip()[:260])


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['names'] and len(a) >= 3: names(*a[1:4])
    elif a[:1] == ['text'] and len(a) >= 3: [print(f'== {t}\n{s}') for t, s in text(a[1], a[2:])]
    elif a[:1] == ['transfers'] and len(a) == 4 and a[1] in WORD: transfers(*a[1:])
    else: sys.exit(__doc__)
