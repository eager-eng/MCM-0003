from 问题五 import *
configs=[(s,) for s in sites]+list(itertools.combinations(sites,2))
def main():
 for b in 'OM':
    for pos in [()]+configs:
        for k in keys:run(k,b,pos,400,300001)
        print('train',b,pos,flush=True)
def lock():
 cfg=json.loads((pr5/'锁定站位.json').read_text('utf8'))
 return {b+h:(b,tuple(v)) for b in 'OM' for h,v in cfg.items()}
def formal():
 for name,(b,pos) in lock().items():
    for ix,k in enumerate(cases):
        run(k,b,pos,2000,1)
        if ix%10==0:print(name,ix,flush=True)
if __name__=='__main__':
 if 'train' in sys.argv:main()
 if 'formal' in sys.argv:formal()
