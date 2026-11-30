import subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
H=os.path.dirname(os.path.abspath(__file__))
def run(j):
    w,m,l,d=j; r=subprocess.run([sys.executable,H+'/build.py',w,m,l,d],capture_output=True,text=True)
    open(f'{H}/logs/{w}__{l}.log','w',encoding='utf-8').write(r.stdout+r.stderr)
    print(w,l,r.returncode,(r.stderr.strip().splitlines() or [''])[-1][:160],flush=True)
jobs=[l.rstrip('\n').split('\t') for l in open(sys.argv[1])]
with ThreadPoolExecutor(int(sys.argv[2])) as ex: list(ex.map(run,jobs))
