# 13a（2026-12-11h）：GAS の v2（4シート）・migrateToV2 の冪等性・CRUD を node で確かめる（tests/gas_v2.js）
import subprocess,os,sys
here=os.path.dirname(os.path.abspath(__file__))
r=subprocess.run(['node',os.path.join(here,'gas_v2.js')],capture_output=True,text=True,encoding='utf-8')
print(r.stdout);print(r.stderr,file=sys.stderr)
if r.returncode: print('errors',['node exit %d'%r.returncode])
