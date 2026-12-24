from review import *
def a(k,d,M=True):return assess(defaultdict(set,d),k,360,1800,M)
assert a('P',{'P':{(360,'nor',400)}})['延续']
assert a('P',{'P':{(300,'nor',320),(450,'nor',500)},'Pstop':{(320,'nor')}})['再启']
assert a('P',{'P':{(300,'nor',320),(450,'nor',500)}})['未决']
assert a('P',{'P':{(1800,'nor',1850)}})['初启']
assert not a('P',{'P':{(1801,'nor',1900)}})['初启']
assert a('V',{'ev':{(250,500,0)}},False)['追记']
assert a('V',{'intub':{400},'air':{450},'Vweak':{400,450}})['补源']
assert a('P',{'P':{(400,'nor',inf),(440,'nor',inf)},'order':{(200,'nor')}},False)['双证']
assert not a('P',{'order':{(400,'nor')}},False)['初启']
print('9 checks passed')
