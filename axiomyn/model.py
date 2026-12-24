import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score,brier_score_loss,average_precision_score
from sklearn.model_selection import train_test_split

def dataset(seed=42,n=4000):
    r=np.random.default_rng(seed)
    load=r.uniform(.15,1,n); wear=r.beta(2,5,n)
    temp=30+50*load+25*wear+r.normal(0,5,n)
    vib=1+3*load+12*wear+r.normal(0,.7,n)
    pressure=4+6*load+5*wear+r.normal(0,.5,n)
    x=np.column_stack([temp,vib,pressure,load])
    p=1/(1+np.exp(-(-5+.035*(temp-50)+.48*vib+.16*pressure+1.2*wear)))
    return x,r.binomial(1,p)

def train():
    x,y=dataset()
    xt,xv,yt,yv=train_test_split(x,y,test_size=.25,random_state=42,stratify=y)
    b=make_pipeline(StandardScaler(),LogisticRegression(random_state=42)).fit(xt,yt)
    m=make_pipeline(StandardScaler(),MLPClassifier(hidden_layer_sizes=(16,8),max_iter=300,early_stopping=True,random_state=42)).fit(xt,yt)
    p=m.predict_proba(xv)[:,1]
    return m,dict(dataset="synthetic-v1",model="MLP (16,8)",train_rows=len(yt),test_rows=len(yv),roc_auc=float(roc_auc_score(yv,p)),baseline_logistic_auc=float(roc_auc_score(yv,b.predict_proba(xv)[:,1])),average_precision=float(average_precision_score(yv,p)),brier=float(brier_score_loss(yv,p)))
