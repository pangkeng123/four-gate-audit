# -*- coding: utf-8 -*-
"""
随机性审计框架（纯 Python，无第三方统计依赖）
学术级三件套：
  1. 卡方检验 p 值（正则化上不完全 gamma 函数）
  2. BH (Benjamini-Hochberg) FDR 多重检验校正
  3. 效应量 Cramér's V + 样本内外残差相关性复现检验
检验结果只有在「BH 校正后仍显著」+「样本外复现」+「效应量够大」三条同时满足时，
才判定为真实偏差，否则归为噪声。
"""

import math

# ---------- 卡方分布 p 值 ----------
_COF=[76.18009172947146,-86.50532032941677,24.01409824083091,
      -1.231739572450155,0.001208650973866179,-0.000005395239384953]
def _gammln(xx):
    x=xx; y=xx; tmp=x+5.5; tmp-=(x+0.5)*math.log(tmp)
    ser=1.000000000190015
    for j in range(6):
        y+=1; ser+=_COF[j]/y
    return -tmp+math.log(2.5066282746310005*ser/x)

def _gser(a,x):
    itmax=500; eps=1e-15
    ap=a; s=1.0/a; d=s
    for n in range(1,itmax+1):
        ap+=1; d*=x/ap; s+=d
        if abs(d)<abs(s)*eps: break
    return s*math.exp(-x+a*math.log(x)-_gammln(a))

def _gcf(a,x):
    itmax=500; eps=1e-15; fpmin=1e-300
    b=x+1-a; c=1/fpmin; d=1/b; h=d
    for i in range(1,itmax+1):
        an=-i*(i-a); b+=2
        d=an*d+b
        if abs(d)<fpmin: d=fpmin
        c=b+an/c
        if abs(c)<fpmin: c=fpmin
        d=1/d; de=d*c; h*=de
        if abs(de-1)<eps: break
    return math.exp(-x+a*math.log(x)-_gammln(a))*h

def chi2_sf(chi2,df):
    """卡方分布上尾概率 P(X>chi2)。"""
    if chi2<=0: return 1.0
    a=df/2.0; x=chi2/2.0
    if x<a+1: return max(0.0,min(1.0,1.0-_gser(a,x)))
    return max(0.0,min(1.0,_gcf(a,x)))

# ---------- 均匀性（拟合优度）检验 ----------
def uniformity(observed, probs=None):
    """observed: 各类频数列表; probs: 理论概率(默认均匀)。"""
    k=len(observed); n=sum(observed)
    if probs is None: probs=[1.0/k]*k
    if n==0: return {"chi2":0,"df":k-1,"p":1.0,"V":0.0,"resid":[0.0]*k,"n":0}
    chi2=0.0; resid=[]
    for o,p in zip(observed,probs):
        e=n*p
        chi2+=(o-e)**2/e if e>0 else 0
        resid.append((o-e)/math.sqrt(e) if e>0 else 0.0)
    df=k-1
    V=math.sqrt(chi2/(n*min(k-1,1))) if n>0 else 0  # 单行拟合: min(r-1,c-1)=1
    return {"chi2":chi2,"df":df,"p":chi2_sf(chi2,df),"V":V,"resid":resid,"n":n}

# ---------- 列联表独立性检验 ----------
def independence(rows, cols, labels_rows=None, labels_cols=None):
    """rows: 行类别标签序列; cols: 对应列类别标签序列。"""
    rk=sorted(set(rows)); ck=sorted(set(cols))
    ri={v:i for i,v in enumerate(rk)}; ci={v:i for i,v in enumerate(ck)}
    R=len(rk); C=len(ck)
    obs=[[0]*C for _ in range(R)]
    for a,b in zip(rows,cols): obs[ri[a]][ci[b]]+=1
    n=sum(sum(row) for row in obs)
    rt=[sum(row) for row in obs]; ct=[sum(obs[i][j] for i in range(R)) for j in range(C)]
    chi2=0.0; resid=[]
    for i in range(R):
        for j in range(C):
            e=rt[i]*ct[j]/n if n else 0
            chi2+=(obs[i][j]-e)**2/e if e>0 else 0
            resid.append((obs[i][j]-e)/math.sqrt(e) if e>0 else 0.0)
    df=(R-1)*(C-1)
    V=math.sqrt(chi2/(n*min(R-1,C-1))) if n and min(R-1,C-1)>0 else 0
    return {"chi2":chi2,"df":df,"p":chi2_sf(chi2,df),"V":V,"resid":resid,"n":n,
            "R":R,"C":C,"row_labels":labels_rows or rk,"col_labels":labels_cols or ck}

# ---------- BH FDR 校正 ----------
def bh_fdr(pvals, alpha=0.05):
    """返回 (adjusted_p, rejected_bool)。"""
    m=len(pvals)
    if m==0: return [],[]
    order=sorted(range(m),key=lambda i:pvals[i])
    ranked=[pvals[i] for i in order]
    adj=[1.0]*m
    prev=1.0
    for k in range(m,0,-1):
        val=ranked[k-1]*m/k
        prev=min(prev,val)
        adj[order[k-1]]=min(prev,1.0)
    rejected=[adj[i]<=alpha for i in range(m)]
    return adj,rejected

# ---------- 样本内外复现：残差向量相关性 ----------
def pearson(a,b):
    n=len(a)
    if n==0: return 0.0
    ma=sum(a)/n; mb=sum(b)/n
    num=sum((x-ma)*(y-mb) for x,y in zip(a,b))
    den=(sum((x-ma)**2 for x in a)*sum((y-mb)**2 for y in b))**0.5
    return num/den if den>0 else 0.0

def root(n):
    n=int(n)
    while n>=10:
        n=sum(int(c) for c in str(n))
    return n

def make_test(name,category,whole_fn,half_fn):
    """
    whole_fn() -> dict(chi2,df,p,V,resid,n[,R,C,labels...])
    half_fn()  -> (dict前半, dict后半)
    复现 = 前后半残差向量 Pearson 相关（>0 表示偏差方向一致）
    """
    w=whole_fn()
    a,b=half_fn()
    repro=pearson(a["resid"],b["resid"])
    return {"name":name,"category":category,"chi2":round(w["chi2"],2),"df":w["df"],
            "p":w["p"],"V":round(w["V"],4),"n":w["n"],"repro":round(repro,3),
            "extra":{k:w[k] for k in w if k in ("R","C","row_labels","col_labels")}}
