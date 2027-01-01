# The fire a burning blade leaves where it went: a slab of burning gas dragged along with the blade, solved in 3D (incompressible, MacCormack advection, pressure by FFT, periodic
# along the way x and through the sheet z), and looked at through the sheet: glow and soot summed up along the sight line.
# python wake.py <outdir> [seed]  ->  wXX.npy (rows y, columns x) at several ages; pack_wake.py makes the texture of them (src/12a2-wake-data.js)
import sys,os,time,numpy as np
from numba import njit,prange
from scipy.fft import rfftn,irfftn
F=np.float32
@njit(fastmath=True,inline='always')
def smp(f,x,y,z):
    nx,ny,nz=f.shape;y=min(max(y,0.),ny-1.001);i=int(np.floor(x));j=int(y);k=int(np.floor(z));a=x-i;b=y-j;c=z-k;i%=nx;k%=nz;I=(i+1)%nx;K=(k+1)%nz;J=j+1
    return ((f[i,j,k]*(1-a)+f[I,j,k]*a)*(1-b)+(f[i,J,k]*(1-a)+f[I,J,k]*a)*b)*(1-c)+((f[i,j,K]*(1-a)+f[I,j,K]*a)*(1-b)+(f[i,J,K]*(1-a)+f[I,J,K]*a)*b)*c
@njit(parallel=True,fastmath=True)
def adv(f,u,v,w,dt):
    nx,ny,nz=f.shape;A=np.empty_like(f);O=np.empty_like(f)
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                a=.5*dt*u[i,j,k];b=.5*dt*v[i,j,k];c=.5*dt*w[i,j,k];x=i-a;y=j-b;z=k-c
                A[i,j,k]=smp(f,i-dt*smp(u,x,y,z),j-dt*smp(v,x,y,z),k-dt*smp(w,x,y,z))
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                a=.5*dt*u[i,j,k];b=.5*dt*v[i,j,k];c=.5*dt*w[i,j,k]
                r=smp(A,i+dt*smp(u,i+a,j+b,k+c),j+dt*smp(v,i+a,j+b,k+c),k+dt*smp(w,i+a,j+b,k+c))
                X=i-dt*smp(u,i-a,j-b,k-c);Y=min(max(j-dt*smp(v,i-a,j-b,k-c),0.),ny-1.001);Z=k-dt*smp(w,i-a,j-b,k-c);p=int(np.floor(X));q=int(Y);r_=int(np.floor(Z));lo=1e30;hi=-1e30
                for d in range(8):
                    g=f[(p+(d&1))%nx,q+((d>>1)&1),(r_+(d>>2))%nz]
                    if g<lo:lo=g
                    if g>hi:hi=g
                O[i,j,k]=min(max(A[i,j,k]+.5*(f[i,j,k]-r),lo),hi)
    return O
@njit(parallel=True,fastmath=True)
def curl(u,v,w,eps):
    nx,ny,nz=u.shape;O=np.zeros((nx,ny,nz,4),np.float32)
    for i in prange(nx):
        I=(i+1)%nx;H=(i-1)%nx
        for j in range(1,ny-1):
            for k in range(nz):
                K=(k+1)%nz;L=(k-1)%nz;a=.5*(w[i,j+1,k]-w[i,j-1,k]-v[i,j,K]+v[i,j,L]);b=.5*(u[i,j,K]-u[i,j,L]-w[I,j,k]+w[H,j,k]);c=.5*(v[I,j,k]-v[H,j,k]-u[i,j+1,k]+u[i,j-1,k]);O[i,j,k,0]=a;O[i,j,k,1]=b;O[i,j,k,2]=c;O[i,j,k,3]=np.sqrt(a*a+b*b+c*c)
    for i in prange(nx):
        I=(i+1)%nx;H=(i-1)%nx
        for j in range(2,ny-2):
            for k in range(nz):
                K=(k+1)%nz;L=(k-1)%nz;a=O[I,j,k,3]-O[H,j,k,3];b=O[i,j+1,k,3]-O[i,j-1,k,3];c=O[i,j,K,3]-O[i,j,L,3];l=eps/(np.sqrt(a*a+b*b+c*c)+1e-4);x,y,z=O[i,j,k,0],O[i,j,k,1],O[i,j,k,2];u[i,j,k]+=l*(b*z-c*y);v[i,j,k]+=l*(c*x-a*z);w[i,j,k]+=l*(a*y-b*x)
def nz_(N,rng,l,oct=3,g=.55):
    """noise that repeats, l: size of its lumps along x, y, z"""
    K=[np.fft.fftfreq(n)*n for n in N[:2]]+[np.fft.rfftfreq(N[2])*N[2]];k=np.sqrt(sum((a.reshape([-1 if i==d else 1 for i in range(3)])*l[d]/N[d])**2 for d,a in enumerate(K)));S=np.exp(-((k-1)/.6)**2)
    for o in range(1,oct):S=S+g**o*np.exp(-((k/2**o-1)/.6)**2)
    S[0,0,0]=0;f=irfftn(rfftn(rng.standard_normal(N).astype(F),workers=4)*S,N,workers=4);return (f/f.std()).astype(F)
def main(out,seed=3,nx=640,ny=176,nz=48):
    os.makedirs(out,exist_ok=True);N=(nx,ny,nz);rng=np.random.default_rng(seed);t0=time.time();nx,ny,nz=N
    y=((np.arange(ny)+.5)/ny)[None,:,None];z=((np.arange(nz)+.5)/nz-.5)[None,None,:]
    kx=(2*np.pi*np.fft.fftfreq(nx))[:,None,None];ky=(2*np.pi*np.fft.fftfreq(ny))[None,:,None];kz=(2*np.pi*np.fft.rfftfreq(nz))[None,None,:];s=lambda k:np.sin(k);D=s(kx)**2+s(ky)**2+s(kz)**2;D[D<1e-9]=1;
    def project(u,v,w,dv=None):
        U,V,W=[rfftn(q,workers=4) for q in(u,v,w)];P=(1j*(s(kx)*U+s(ky)*V+s(kz)*W)-(0 if dv is None else rfftn(dv,workers=4)))/D
        return[irfftn(Q+1j*s(k)*P,N,workers=4).astype(F) for Q,k in((U,kx),(V,ky),(W,kz))]
    # streaks of fuel, drawn out along the way; the edge at the tip (y .86) sharp, the one at the guard ragged
    a=nz_(N,rng,(nx*.5,13,20),3);b=nz_(N,rng,(120,34,24),3);c=nz_(N,rng,(60,9,12),2)
    lo=.52+.05*nz_((nx,1,1),rng,(200,1,1),2);hi=.82+.010*nz_((nx,1,1),rng,(200,1,1),2);th=.17*(1+.3*b)
    # the nearer to the guard the fewer streaks there are, each with its own long thin ends
    m=np.clip((hi-y)/.02,0,1)*np.clip((th-np.abs(z))/.07,0,1);Q=(m*np.clip(.55+.50*a+.12*c+np.minimum(0,(y-lo)*4.2),0,1)).astype(F);T=Q*.9;S=np.zeros(N,F)
    drag=m*(.55+.25*a)+.0;u=(drag*5.2).astype(F);v=(.34*b+.12*c).astype(F)*F(.9);w=(.35*a+.25*b).astype(F)*F(.8);u+=(.3*c).astype(F);u,v,w=project(u,v,w);n=0
    marks=[4,10,18,28,40]
    for t in range(1,marks[-1]+1):
        q=Q*F(.10);Q=Q-q;T=np.minimum(1.1,T+q*.9);S=S+q*.30;dv=(q*.9).astype(F);dv-=dv.mean();v+=T*.035          # burns, opens up, and is carried off to the free side
        T=np.maximum(T-(.006+.020*T*T),0);S*=.985;u*=.992;u,v,w=project(u,v,w,dv)
        # the small whirls are kept up
        curl(u,v,w,.045)
        u2,v2,w2=adv(u,u,v,w,1.),adv(v,u,v,w,1.),adv(w,u,v,w,1.);T,Q,S=adv(T,u,v,w,1.),adv(Q,u,v,w,1.),adv(S,u,v,w,1.);u,v,w=u2,v2,w2
        if t in marks:
            e=np.clip(T,0,1.1)**3*3.;k=S*.10+T*.05;I=np.zeros((nx,ny),F);tr=np.ones((nx,ny),F)
            for j in range(nz):I+=tr*e[:,:,j];tr*=np.exp(-k[:,:,j])
            np.save(f'{out}/w{n}.npy',np.stack([I/nz,1-tr],-1).transpose(1,0,2));print(t,'%.0fs'%(time.time()-t0),'max',I.max()/nz,'T',T.max(),flush=True);n+=1
if __name__=='__main__':main(sys.argv[1],*map(int,sys.argv[2:]))
