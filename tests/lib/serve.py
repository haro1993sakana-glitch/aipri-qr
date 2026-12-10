# テスト用の静的サーバー（run_all.sh から使う）。使い方：python tests/lib/serve.py 8767 <フォルダ>
# python -m http.server は待ち行列が5つだけで、テストを同時に流すと接続をことわり、アプリの読みこみが止まる（15a）。
# ここでは待ち行列を大きくし、たくさん同時に読みこまれても受ける。
# - localhost は ::1 が先に来る。IPv4 だけで受けると、接続のたびにブラウザが ::1 をあきらめるまで待つので、::1 と 127.0.0.1 の両方で受ける
# - fixtures には家族の写真・データがあるので、LAN には出さない（このパソコンの中からだけ）
import sys,os,socket,threading,functools,http.server
class Srv(http.server.ThreadingHTTPServer):
    request_queue_size=128;daemon_threads=True
class Srv6(Srv):address_family=socket.AF_INET6
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
port=int(sys.argv[1]);root=os.path.abspath(sys.argv[2] if len(sys.argv)>2 else '.')
H=functools.partial(Q,directory=root)
try:threading.Thread(target=Srv6(('::1',port),H).serve_forever,daemon=True).start()
except OSError:pass   # IPv6 がない環境
Srv(('127.0.0.1',port),H).serve_forever()
