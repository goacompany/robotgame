import sys;sys.path.insert(0,'f');from jn import joints
def show(rng,ks,w='A',J=None):
    J=J or joints()
    for i in rng:print(i,*[k+' '+' '.join('%5.1f'%v for v in J[w][min(i,len(J[w])-1)][k]) for k in ks])
    return J
if __name__=='__main__':show(range(*map(int,sys.argv[2].split(':'))),sys.argv[3].split(','),sys.argv[1])
