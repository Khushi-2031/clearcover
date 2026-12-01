import sys, json, numpy as np, pandas as pd, statsmodels.api as sm
from sklearn.model_selection import train_test_split, cross_val_score, KFold
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error, accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix
d = pd.read_csv(sys.argv[1])
num = ['Age','Annual Income','Number of Dependents','Health Score','Previous Claims','Insurance Duration']
cat = ['Smoking Status','Exercise Frequency','Location','Policy Type','Marital Status','Occupation']
X = pd.DataFrame(index=d.index)
meta = {}
for c in num:
    v = d[c].copy()
    if c=='Annual Income': v = np.log1p(v)
    miss = v.isna()
    med = v.median(); v = v.fillna(med)
    mu, sd = v.mean(), v.std()
    X[c] = (v-mu)/sd
    meta[c] = dict(median=float(med), mean=float(mu), sd=float(sd), log=c=='Annual Income')
    if miss.mean()>0.05: X[c+' missing'] = miss.astype(float)
base = {}
for c in cat:
    v = d[c].fillna('Unknown')
    dm = pd.get_dummies(v, prefix=c, prefix_sep=': ', dtype=float)
    ref = v.value_counts().index[0] if c not in ('Smoking Status','Policy Type','Location','Exercise Frequency') else {'Smoking Status':'No','Policy Type':'Basic','Location':'Rural','Exercise Frequency':'Daily'}[c]
    base[c] = ref
    dm = dm.drop(columns=[f'{c}: {ref}'])
    X = pd.concat([X, dm], axis=1)
y = np.log1p(d['Premium Amount'])
Xtr, Xte, ytr, yte, dtr, dte = train_test_split(X, y, d, test_size=0.2, random_state=42)
ols = sm.OLS(ytr, sm.add_constant(Xtr)).fit()
pred_te = ols.predict(sm.add_constant(Xte, has_constant='add'))
ci = ols.conf_int(0.05)
coefs = [dict(name=k, b=float(ols.params[k]), se=float(ols.bse[k]), t=float(ols.tvalues[k]), p=float(ols.pvalues[k]), lo=float(ci.loc[k,0]), hi=float(ci.loc[k,1])) for k in ols.params.index]
cv = cross_val_score(LinearRegression(), X, y, cv=KFold(5, shuffle=True, random_state=1), scoring='r2')
raw_pred = np.expm1(pred_te); raw_y = np.expm1(yte)
# classification view: high premium (above train median)
thr_y = float(np.median(ytr)); ytrue = (yte>thr_y).astype(int)
thr_s = float(np.median(ols.predict(sm.add_constant(Xtr))))
yhat = (pred_te>thr_s).astype(int)
cls = dict(threshold_premium=float(np.expm1(thr_y)), accuracy=accuracy_score(ytrue,yhat), precision=precision_score(ytrue,yhat), recall=recall_score(ytrue,yhat), f1=f1_score(ytrue,yhat), auc=roc_auc_score(ytrue,pred_te), cm=confusion_matrix(ytrue,yhat).tolist(), n=int(len(ytrue)))
# ROC points
from sklearn.metrics import roc_curve
fpr,tpr,_ = roc_curve(ytrue,pred_te); idx=np.linspace(0,len(fpr)-1,40).astype(int)
cls['roc']=[[round(float(fpr[i]),4),round(float(tpr[i]),4)] for i in idx]
# policy type classifier (is 'which policy' learnable from profile?)
Xp = X[[c for c in X.columns if not c.startswith('Policy Type')]]
pt = d['Policy Type']
a,b,c_,e = train_test_split(Xp, pt, test_size=0.2, random_state=42, stratify=pt)
lg = LogisticRegression(max_iter=2000).fit(a,c_)
pp = lg.predict(b); pr = lg.predict_proba(b)
ptc = dict(classes=list(lg.classes_), accuracy=accuracy_score(e,pp), f1_macro=f1_score(e,pp,average='macro'), precision_macro=precision_score(e,pp,average='macro',zero_division=0), recall_macro=recall_score(e,pp,average='macro'), auc_ovr=roc_auc_score(e,pr,multi_class='ovr'), majority=float(e.value_counts(normalize=True).max()))
out = dict(n=int(len(d)), n_train=int(len(Xtr)), n_test=int(len(Xte)), target='log(1+Premium Amount)',
  r2=ols.rsquared, adj_r2=ols.rsquared_adj, f=float(ols.fvalue), f_p=float(ols.f_pvalue), aic=ols.aic, k=int(ols.df_model),
  test_r2=r2_score(yte,pred_te), cv_r2_mean=float(cv.mean()), cv_r2_sd=float(cv.std()),
  test_rmse_log=float(mean_squared_error(yte,pred_te)**.5), test_mae_raw=float(mean_absolute_error(raw_y,raw_pred)), premium_median=float(d['Premium Amount'].median()),
  coefs=coefs, meta=meta, base=base, cls=cls, policy_clf=ptc, columns=list(X.columns))
json.dump(out, open(sys.argv[2],'w'), indent=1, default=float)
print({k:(round(v,4) if isinstance(v,float) else v) for k,v in out.items() if k not in('coefs','meta','columns','cls','policy_clf')})
print({k:v for k,v in cls.items() if k!='roc'}); print(ptc)
for c in sorted(coefs,key=lambda x:x['p'])[:40]: print(f"{c['name'][:38]:38s} b={c['b']:+.4f} p={c['p']:.2e} CI[{c['lo']:+.4f},{c['hi']:+.4f}]")
