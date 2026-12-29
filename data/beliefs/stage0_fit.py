"""For paper/sage_v2_beliefs_check.md: does one factor on the odds of leaving unemployment for work reproduce the French gaps between
expected and realised job finding at 3, 6 and 12 months? The gate asks for all three within two standard errors.

  data   france_job_finding.csv, eight waves. Error of the mean gap: the larger of the sampling error and the spread between waves
  model  exits by duration of version 2.1, inactivity to work at ages 25 to 54 (the pilot's starting point), everyone unemployed at a date.
         The factor multiplies the odds of finding work each quarter and leaves the true exits as they are
Checks: the factor applied to exits from inactivity too, and exits scaled so that the true rate at 3 months is the survey's.

    python3 data/beliefs/stage0_fit.py
"""
import csv, os
HERE = os.path.dirname(os.path.abspath(__file__))
R = list(csv.DictReader(l for l in open(os.path.join(HERE, "france_job_finding.csv")) if not l.startswith("#")))
H=(3,6,12);K=80
def agg(m,drop=None):
    r=[x for x in R if int(x['months'])==m]; n=len(r); g=[float(x['expected'])-float(x['realised']) for x in r]; M=sum(g)/n
    within=(sum(float(x['expected_se'])**2+float(x['realised_se'])**2 for x in r))**.5/n; between=(sum((a-M)**2 for a in g)/(n-1)/n)**.5
    return M,within,between,sum(float(x['expected']) for x in r)/n,sum(float(x['realised']) for x in r)/n
G={m:agg(m) for m in (1,3,6,12)}
for m in G: print(m,'months: gap %.1f, se within %.2f, between waves %.2f, expected %.1f realised %.1f'%G[m])
haz=[.43797,.34028,.24867,.24867,.10308]
def exits(k,sN=.168,scale=1):
    h=[haz[0],haz[1],haz[2],haz[2]]+[haz[3]]*4+[haz[4]]*(K-8); h=[scale*a for a in h]
    w=[a*(1-sN) for a in h]; n=[a*sN for a in h]
    d=[1+(k-1)*a for a in w]; return [k*a/b for a,b in zip(w,d)],[a/b for a,b in zip(n,d)]
def stock(sc=1):
    w,n=exits(1,scale=sc); s=[1.]
    for a,b in zip(w[:-1],n[:-1]): s.append(s[-1]*(1-a-b))
    t=sum(s); return [a/t for a in s]
def back(k,vE=.08,vU=.03681,sc=1,inact=1):
    w,nn=exits(k,scale=sc); u=stock(sc); N=e=0.;o=[]; v=k*vE/(1+(k-1)*vE) if inact==2 else vE
    for q in range(8):
        e+=sum(a*b for a,b in zip(u,w))+N*v; tn=sum(a*b for a,b in zip(u,nn))
        u2=[N*vU]+[a*(1-b-c) for a,b,c in zip(u,w,nn)][:-1]; N=N*(1-v-vU)+tn; u=u2; o.append(100*e)
    return dict(zip((3,6,12,24),(o[0],o[1],o[3],o[7])))
def fit(**kw):
    t=back(1,**kw); se={m:max(G[m][1],G[m][2]) for m in H}
    f=lambda k:sum(((back(k,**kw)[m]-t[m]-G[m][0])/se[m])**2 for m in H)
    ks=[1+.01*i for i in range(900)]; k=min(ks,key=f); b=back(k,**kw)
    print(kw,'factor %.2f'%k,'true',{m:round(v,1) for m,v in t.items()},'believed',{m:round(v,1) for m,v in b.items()})
    for m in H: print('   %2d months: model gap %.1f, survey %.1f, off by %.1f standard errors'%(m,b[m]-t[m],G[m][0],(b[m]-t[m]-G[m][0])/se[m]))
    print('   one horizon at a time:',{m:round(min(ks,key=lambda k:abs(back(k,**kw)[m]-t[m]-G[m][0])),2) for m in H}, 'worst (points) %.1f'%max(abs(b[m]-t[m]-G[m][0]) for m in H))
fit(); fit(inact=2); 
# same test on exits scaled so the true 3-month rate equals the survey's realised one
lo,hi=1,2.2
for _ in range(50):
    c=(lo+hi)/2; lo,hi=(c,hi) if back(1,sc=c)[3]<G[3][4] else (lo,c)
print('exits scaled by %.2f to the realised rate at 3 months'%lo); fit(sc=lo)
