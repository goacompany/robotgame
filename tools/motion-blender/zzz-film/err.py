import pj,pickle;from lib import *
def go(show=.45):
    J=pj.joints();a,e,M=pickle.load(open('ae.pkl','rb'))
    for k,t in(('A',a),('E',e)):
        o=fk(t)
        for S in'RL':
            d=np.array([np.linalg.norm(np.array(J[k][f]['hand'+S])-o['ha'+S][f]) for f in range(len(t))]);h=np.array([J[k][f]['hand'+S] for f in range(len(t))]);v=np.linalg.norm(np.diff(h,axis=0),axis=1);b=[i for i in range(len(t)) if d[i]>show];print(k,S,'off mean',d.mean().round(2),'max',d.max().round(2),'at',d.argmax(),'frames',b[:60],'fast',[(i,v[i].round(1)) for i in range(len(v)) if v[i]>1.3])
if __name__=='__main__':go()
