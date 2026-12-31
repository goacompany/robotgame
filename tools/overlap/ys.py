from ovk import *
def rx(e):
    M=np.eye(4);M[:3,:3]=Rx(e);return M
def tr(x,y,z):
    M=np.eye(4);M[:3,3]=(x,y,z);return M
