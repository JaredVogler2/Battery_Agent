"""Optional independent implementation of the fixed-fold voltage fits."""
import csv
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from audit import ROOT


def check():
    with (ROOT/'prefixes.csv').open() as f:
        rows=list(csv.DictReader(f))
    with (ROOT/'predictions.csv').open() as f:
        published={r['record']:r for r in csv.DictReader(f) if r['cohort']=='primary'}
    x=np.array([[float(row[f'V{i}']) for i in range(1,16)] for row in rows])
    y=np.array([float(row['mAh']) for row in rows])
    fold=np.array([row['fold'] for row in rows])
    models={'ridge15':make_pipeline(StandardScaler(),Ridge(alpha=1,solver='svd')),
            'nn15':KNeighborsRegressor(n_neighbors=1,algorithm='brute')}
    for label,model in models.items():
        expected=np.array([float(published[row['record']][label]) for row in rows])
        actual=np.empty_like(y)
        for k in np.unique(fold):
            test=fold==k
            actual[test]=model.fit(x[~test],y[~test]).predict(x[test])
        np.testing.assert_allclose(actual,expected,atol=1e-6,rtol=0)
        print(label,'maximum absolute prediction difference (mAh)',max(abs(actual-expected)))


if __name__=='__main__':
    check()
