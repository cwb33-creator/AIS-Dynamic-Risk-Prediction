import os,sys
from pathlib import Path
U=Path(__file__).resolve().parent
sys.path.insert(0,str(U.parent/'review03'))
from imaging import *
os.chdir(U)
F=U/'private';T=U/'汇总'
for folder in [F,T]:folder.mkdir(exist_ok=True)
