import sys,os,csv,re,math
from pathlib import Path
from collections import Counter,defaultdict
U=Path(__file__).resolve().parent;A=U.parent/'private'
sys.path.insert(0,str(U.parent))
import core
os.chdir(U)
P=core.P=U/'private';P.mkdir(exist_ok=True)
G=U/'汇总';G.mkdir(exist_ok=True)
q=core.q;m=core.m
e=(U.parent/'extract_e.py').read_text(encoding='utf-8-sig').split('"""')[1]
def read(f):
 with open(f,encoding='utf-8-sig',newline='') as stream:yield from csv.DictReader(stream)
def save(f,z):
 with open(f,'w',encoding='utf-8-sig',newline='') as stream:
  w=csv.DictWriter(stream,fieldnames=list(z[0]));w.writeheader();w.writerows(z)
def pull(d,s,f):q(d,(m if d=='M' else e)+s,f)
