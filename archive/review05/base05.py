import sys,os,statistics,math
from pathlib import Path
V=Path(__file__).resolve().parent
sys.path.insert(0,str(V.parent/'review04'))
from setup04 import *
import numpy as np
os.chdir(V)
L=V/'private';O=V/'汇总'
for folder in (L,O):folder.mkdir(exist_ok=True)
K=['hr','rr','spo']
def med(a):return statistics.median(a)
def rate(a,b):return round(100*a/b,2) if b else ''
