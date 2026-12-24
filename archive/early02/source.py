import sys,os
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import core
os.chdir(D)
core.P=D/'private';core.P.mkdir(exist_ok=True)
from core import *
