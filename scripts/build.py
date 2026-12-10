# アイプリQR のビルド（15b）：src/ から、公開する1つの index.html と gas/index.html（GAS 用・同じ中身）を作る。
# 使い方：python scripts/build.py           作る（src/ を直したら、かならずこれ。python がなければ python3）
#         python scripts/build.py --check   作らずに、index.html・gas/index.html が src/ と同じかだけ見る（run_all.sh が使う）
#         python scripts/build.py --force   index.html を直接直してあっても、src/ から作りなおす（直した分は消える）
# しくみ：src/template.html の「<!--@include ファイル-->」だけの行を、src/ のそのファイルの中身におきかえる（1文字も足さない）。
#   改行は LF にそろえる（Windows で git が CRLF にしても、同じ中身なら「同じ」とみなす）。BOM は外す。
# たしかめること（あれば止まる）：
#   - <script> から さいごまでに「/*」がある（GAS の HtmlService が消してしまう）
#   - APP_VER（src/js/19-nav-boot.js）と version.txt がちがう
#   - include の書き方がちがう行・ない ファイル・src/js/ にあるのに include していない js（番号の順でならべる）
#   - index.html が直接直されている（そのまま作ると、直した分が消える。src/ に移すか --force）
import os,re,sys,hashlib,subprocess
for _s in (sys.stdout,sys.stderr):   # Git Bash・Windows でも日本語が文字化けしないように
    try:_s.reconfigure(encoding='utf-8')
    except Exception:pass
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));SRC=os.path.join(ROOT,'src')
OUTS=[os.path.join(ROOT,'index.html'),os.path.join(ROOT,'gas','index.html')]
INC=re.compile(r'^<!--@include ([\w./-]+)-->$')
def read(p):return open(p,encoding='utf-8-sig').read()   # CRLF も LF として読む・BOM は外す
def stop(msg):print('ビルドできません：\n- '+'\n- '.join(msg if isinstance(msg,list) else [msg]));sys.exit(1)
def build():
    out=[];where=[];ng=[];used=[]   # where＝出した行が src/ のどのファイルの何行目か（エラーの場所を出すため）
    for n,line in enumerate(read(os.path.join(SRC,'template.html')).splitlines(),1):
        m=INC.match(line)
        if not m:
            if '@include' in line:ng.append(f'src/template.html の {n} 行目の include の書き方がちがいます（<!--@include js/NN-name.js--> だけの行にする）');continue
            out.append(line);where.append(('template.html',n));continue
        rel=m.group(1);p=os.path.join(SRC,rel)
        if not os.path.isfile(p):ng.append(f'src/template.html の {n} 行目の include「{rel}」のファイルがありません');continue
        used.append(rel)
        for k,l in enumerate(read(p).splitlines(),1):out.append(l);where.append((rel,k))
    js=sorted('js/'+f for f in os.listdir(os.path.join(SRC,'js')) if f.endswith('.js'))
    inc=[u for u in used if u.startswith('js/')]
    if inc!=js:
        miss=[f for f in js if f not in inc]
        ng.append(('src/template.html に include していない js があります：'+'・'.join(miss)) if miss else 'src/template.html の js の include を、ファイルの番号の順にならべてください')
    if ng:stop(ng)
    return '\n'.join(out)+'\n',where
def problems(html,where):
    ng=[];lines=html.split('\n')
    i=next((k for k,l in enumerate(lines) if l=='<script>'),None)   # CLAUDE.md の確認（awk '/^<script>$/{f=1} f' | grep '/\*'）と同じく、<script> の行から さいごまで
    if i is None:ng.append('<script> だけの行が見つかりません')
    else:
        for k in range(i,len(lines)):
            if '/*' in lines[k]:
                f,n=where[k] if k<len(where) else ('?',0);ng.append(f'<script> の中に「/*」があります（src/{f} の {n} 行目）。GAS で消えるので書きかえてください（例：image/&#42;）')
    v=re.search(r"const APP_VER='([^']+)'",html);vt=read(os.path.join(ROOT,'version.txt')).strip()
    if not v or v.group(1)!=vt:ng.append(f"APP_VER（{v and v.group(1)}、src/js/19-nav-boot.js）と version.txt（{vt}）がちがいます")
    return ng
def git(*a):
    try:
        r=subprocess.run(['git',*a],cwd=ROOT,capture_output=True,timeout=20)
        return r.stdout if r.returncode==0 else None
    except Exception:return None
sha=lambda t:hashlib.sha256(t.encode('utf-8')).hexdigest()
def stamp_path():   # さいごに作った index.html のしるし（.git の中。コミットされない）
    d=git('rev-parse','--git-dir');d=d.decode().strip() if d else ''
    return os.path.join(ROOT,d,'aipri_build_stamp') if d else None
def hand_edited(cur):
    # 今の index.html が「さいごに作ったもの」でも「コミットしたもの」でもなければ、だれかが直接直した
    sp=stamp_path()
    if sp and os.path.exists(sp) and open(sp).read().strip()==sha(cur):return False
    head=git('show','HEAD:index.html')
    if head is None:return False   # git がない・まだコミットがない：たしかめられない
    return head.decode('utf-8','replace').replace('\r\n','\n')!=cur
def main():
    html,where=build();ng=problems(html,where)
    if ng:stop(ng)
    if '--check' in sys.argv:
        diff=[os.path.relpath(p,ROOT) for p in OUTS if not os.path.exists(p) or read(p)!=html]
        if diff:print('src/ と同じではありません：'+'・'.join(diff)+'\n  src/ を直したなら python scripts/build.py を。index.html を直接直したなら、その変更を src/ に移してください');sys.exit(1)
        print('src/ と index.html・gas/index.html は同じです');return
    cur=read(OUTS[0]) if os.path.exists(OUTS[0]) else None
    if cur is not None and cur!=html and '--force' not in sys.argv and hand_edited(cur):
        stop('index.html が直接直されています（さいごに作ったもの・コミットしたもの と ちがう）。このまま作ると、その変更は消えます。\n  変更を src/ に移してから、もう一度。消してよければ python scripts/build.py --force')
    for p in OUTS:open(p,'w',encoding='utf-8',newline='').write(html)
    sp=stamp_path()
    if sp:
        try:open(sp,'w').write(sha(html))
        except Exception:pass
    print('作りました：index.html・gas/index.html（%d 行）'%html.count('\n'))
if __name__=='__main__':main()
