"""统一修正后直接读取 l1。回归核验替代旧的 l2 临时复制。"""
from 问题四筛选 import *
if __name__=='__main__':
    for f in (root/'code').glob('q*.cpp'):
        assert 'double y=S[i*11+5]' in f.read_text('utf8')
    assert np.all(S[:527,6]==0) and len(np.unique(S[:527,5]))==19
    print("l1 verified")
