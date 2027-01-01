import pickle,sys;from lib import *
a,e,M=pickle.load(open('ae.pkl','rb'));A=fk(a);E=fk(e)
def s(r,ka,ke):
    for f in r:print(f,'A',*[k+str(A[k][f].round(1).tolist()) for k in ka],'| E',*[k+str(E[k][f].round(1).tolist()) for k in ke])
if __name__=='__main__':
    for x in sys.argv[1:]:r,ka,ke=x.split('/');s(range(*map(int,r.split(':'))),ka.split(','),ke.split(','));print()
