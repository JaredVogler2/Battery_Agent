import numpy as np
from probe import *
from scipy.optimize import root
e=.05
f=np.array([.01,.02,.8,freq[11]])
s=1j*f
L=((1-e)/(A[0,[9,11]]+e))**2
g=((1+e)/(A[1,1]-e))**2
B=np.array([[0,-L[0],1,0],[0,-L[1],0,1],[g,-1.,0,0]])
m=np.array([[20,20,1,1],[1,1,1,1]])[0]
def K(par):
 R,t,W=par
 z=1+s*m*R+s*W/(t+s)
 result=B@(abs(z)**2)
 result[:2]+=L*(abs(z[1])**2-abs(z[1]-19*s[1]*R)**2)
 return result
v=root(K,[2.78,.628,6.217],tol=1e-12).x
R,T,W=v
from scipy.optimize._numdiff import approx_derivative
P=approx_derivative(K,v,method='3-point',abs_step=1e-6)
weights=np.linalg.solve(P[:,:].T,np.r_[0,0,1])
q=weights@B
# account for term at f=.02 as X or Y separately
f=np.array([.01,.02,.02,.8,freq[11]]);s=1j*f;m=np.array([20,20,1,1,1])
q=np.array([weights[2]*g,-weights[2],-weights[:2]@L,weights[0],weights[1]])
a=q@(f*f*m*m)
t=np.sort(np.r_[np.geomspace(.0000001,100000,2001),T])
z=1+s*W/(t[:,None]+s)
b=z.imag@(f*m*q)
M=((z*q)@z.conj().T).real-np.outer(b,b)/a
def info(Y):
 i,j=np.unravel_index(Y.argmax(),Y.shape)
 print(Y[i,j],t[i],t[j])
if __name__=='__main__':
 print(v,weights,q,a,'max',np.diag(M).max(),t[np.diag(M).argmax()])
 info(M)
 k=np.searchsorted(t,T)
 print('max row',M[k].max(),t[M[k].argmax()])
 print('second',M[k-1:k+2,k-1:k+2])
 print('b',b.min(),b.max(),'bY',np.max(z.imag[:,:2]@(f[:2]*q[:2])))

