exec(open("delay18.py").read().split("def delay")[0])
from scipy.special import gammainc
for n in [4,5]:
 k=np.linspace(.03,8,1001)
 M=np.c_[np.ones(len(y)),gammainc(1,times[:,None]*k),gammainc(n,times[:,None]*k)]
 m=M.shape[1]
 v=linprog([0]*m+[1],A_ub=np.r_[np.c_[np.r_[M,-M],-np.ones(12)],np.array([[1]*m+[0]])],b_ub=np.r_[y,-y,100])
 print(n,round(v.fun,4),[(('one' if j<=len(k) else 'seq'),round(float(k[(j-1)%len(k)]),4),round(float(a),2)) for j,a in enumerate(v.x[:-1]) if a>.00001])
 print(v.ineqlin.marginals,(M@v.x[:-1]-y))
