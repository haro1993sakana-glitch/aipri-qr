# ==== scripts/make_meta_fix.py：番号のないひみつの QR に、カード番号を当てる表（meta_fix.json の hNo）を作る ====
# 使いかた：
#   python scripts/make_meta_fix.py <データのフォルダ（aipri_*.json・meta_himitsu.json）> <公式カードの行（gasmock の .js か JSON）> <出力 meta_fix.json> [--report 確認用.md]
#   例：python scripts/make_meta_fix.py tests/fixtures/data tests/fixtures/gasmock_real.js tests/fixtures/data/meta_fix.json --report scratch/meta_fix_report.md
# 当てかた（docs/data_cleanup_plan.md の 規則A・B・D）。自動で1まいに決まるものだけを入れる（並び順や絵で当てるものは入れない）
#   A：データのだん → 公式の候補（スペシャル ○○ → スペシャル、メモリアルカードパック → メモリアルパック、グミ vol.N → GN-、ミルフィー vol.1/2 → TOY-014〜021／031〜038）
#   B：名前（NFKC・空白を外す・おわりの「コーデ」を外す＝アプリの norm と同じ）が、候補の中で1まいだけ → そのカード
#   D：B で決まらず、META.extra（ファン資料）に ID つきで同じ名前が1つだけ → その ID
#   同じカードに2つ以上の QR が当たるときは、どちらも入れない（フレンドカード2まいは、番号の -1/-2 が分からないので）
# 既存の meta_fix.json があれば、hNo 以外（charaFix・ev・songs など）と、手で足した hNo の行（文字列、または "by" が auto でないもの）はそのまま残す
import json, glob, os, re, sys, unicodedata, collections

def norm(s):
    s = unicodedata.normalize('NFKC', str(s or ''))
    s = re.sub(r'\s+', '', s)
    return re.sub(r'コーデ$', '', s)

def load_items(d):
    out = []
    for f in sorted(glob.glob(os.path.join(d, 'aipri_*.json'))):
        x = json.load(open(f, encoding='utf-8'))
        out += x if isinstance(x, list) else x.get('items', [])
    return out

def load_cards(p):
    t = open(p, encoding='utf-8').read()
    if p.endswith('.js'):
        m = re.search(r'const cards=(\[.*?\]\]);', t, re.S)
        t = m.group(1)
    return json.loads(t)

def cands_for(sec, cards):
    h = [r for r in cards if r[1] == 'ひみつのアイプリ']
    if sec.startswith('スペシャル メモリアル'):
        return [r for r in h if r[2] == 'メモリアルパック']
    if sec.startswith('スペシャル'):
        return [r for r in h if r[2] == 'スペシャル']
    m = re.match(r'グミ vol\.(\d+)', sec)
    if m:
        return [r for r in h if r[0].startswith('G' + m.group(1) + '-')]
    m = re.match(r'ミルフィー vol\.(\d+)', sec)
    if m:
        rng = {'1': (14, 21), '2': (31, 38)}.get(m.group(1))
        if not rng:
            return []
        return [r for r in h if re.match(r'TOY-(\d+)$', r[0]) and rng[0] <= int(r[0][4:]) <= rng[1]]
    return []   # リング編は名前がないので、ここでは当てない

def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    rep = sys.argv[sys.argv.index('--report') + 1] if '--report' in sys.argv else None
    if rep in a:
        a.remove(rep)
    data, cardsrc, out = a[:3]
    items = load_items(data)
    cards = load_cards(cardsrc)
    meta = json.load(open(os.path.join(data, 'meta_himitsu.json'), encoding='utf-8'))
    extra = [e for e in meta.get('extra', []) if e.get('id')]
    loose = [x for x in items if not x.get('no')]
    hit = {}
    why = {}
    for x in loose:
        nm = norm(x.get('name') or x.get('coord'))
        if not nm:
            continue
        c = [r for r in cands_for(x.get('sec', ''), cards) if norm(r[5]) == nm]
        if len(c) == 1:
            hit[x['id']] = c[0][0]; why[x['id']] = 'B'
            continue
        if not c:
            e = [e for e in extra if norm(e['name']) == nm]
            if len(e) == 1:
                hit[x['id']] = e[0]['id']; why[x['id']] = 'D'
    # 手で足した行（文字列、または by が auto でないもの）は のこす。手の行と同じカードに当たる自動の行は外す
    old = json.load(open(out, encoding='utf-8')) if os.path.exists(out) else {}
    keep = {k: v for k, v in (old.get('hNo') or {}).items() if isinstance(v, str) or (isinstance(v, dict) and v.get('by') != 'auto')}
    kno = lambda v: v if isinstance(v, str) else v.get('no', '')
    manual = {kno(v) for v in keep.values()}
    for k in [k for k, v in hit.items() if k in keep or v in manual]:
        hit.pop(k); why.pop(k)
    # 同じカードに2つ以上 → 入れない
    n = collections.Counter(hit.values())
    dup = {k for k, v in hit.items() if n[v] > 1}
    for k in dup:
        hit.pop(k); why.pop(k)
    # 公式にもう QR があるカード（番号つきの QR がある）には入れない
    have = {re.sub(r'-\d$', '', x['no']) for x in items if x.get('no')}
    clash = [k for k, v in hit.items() if v in have]
    for k in clash:
        hit.pop(k); why.pop(k)
    hno = {k: {'no': v, 'by': 'auto', 'rule': why[k]} for k, v in sorted(hit.items())}
    hno.update(keep)
    res = dict(old); res['v'] = 1; res['hNo'] = hno
    json.dump(res, open(out, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=1)
    print('番号なし', len(loose), '→ 当てた', len(hit), dict(collections.Counter(why.values())), '／同じカードに重なって外した', len(dup), '／もうQRがあって外した', len(clash), '／手で足した行', len(keep))
    if rep:
        by = {r[0]: r for r in cards}
        L = ['# meta_fix の確認用（自動で当てた行）', '', '| アイテムID | データのだん | データの名前 | → カード番号 | 公式の名前 | 公式のキャラ | 規則 |', '|---|---|---|---|---|---|---|']
        im = {x['id']: x for x in items}
        for k, v in sorted(hit.items(), key=lambda kv: kv[1]):
            x = im[k]; r = by.get(v) or ['', '', '', '', next((e.get('chara', '') for e in extra if e['id'] == v), ''), next((e['name'] for e in extra if e['id'] == v), ''), '']
            L.append(f"| {k} | {x.get('sec','')} | {x.get('name') or x.get('coord')} | {v} | {r[5]} | {r[4]} | {why[k]} |")
        os.makedirs(os.path.dirname(os.path.abspath(rep)), exist_ok=True)
        open(rep, 'w', encoding='utf-8', newline='\n').write('\n'.join(L) + '\n')

if __name__ == '__main__':
    main()
