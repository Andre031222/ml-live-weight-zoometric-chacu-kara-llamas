import os, sys, json, numpy as np, pandas as pd
from joblib import Parallel, delayed
from sklearn.model_selection import StratifiedKFold, KFold, GridSearchCV
from sklearn.inspection import permutation_importance
import nested

BEST = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "03_RESULTS", "nested_2026-12-11", "best_models.json")))


def fit_model(name, X, y, seed, groups):
    est, grid = nested.models(X.shape[1], seed)[name]
    if not grid:
        return est.fit(X, y)
    inner = list(KFold(5, shuffle=True, random_state=seed).split(X)) if len(set(groups)) * 5 > len(groups) else list(StratifiedKFold(5, shuffle=True, random_state=seed).split(X, groups))
    return GridSearchCV(est, grid, cv=inner, scoring="neg_root_mean_squared_error", n_jobs=1, error_score=np.nan).fit(X, y).best_estimator_


def one(dname, rep, k, tr_idx, te_idx, data):
    seed = 1000 * rep + k
    full = nested.load()
    ref = full[~full.NRO.isin(data.iloc[te_idx].NRO)]
    tr, te, _ = nested.clean(data.iloc[tr_idx], data.iloc[te_idx], ref=ref)
    m = BEST[dname]
    ytr, yte = tr.PEVI.values, te.PEVI.values
    full_fit = fit_model(m, tr[nested.Z], ytr, seed, tr.CELL.values)
    imp = permutation_importance(full_fit, tr[nested.Z], ytr, n_repeats=5, random_state=seed, scoring="neg_root_mean_squared_error")
    order = [nested.Z[i] for i in np.argsort(-imp.importances_mean)]
    out = []
    for p in range(1, len(order) + 1):
        v = order[:p]
        f = fit_model(m, tr[v], ytr, seed, tr.CELL.values)
        pred = np.ravel(f.predict(te[v]))
        out.append(dict(dataset=dname, model=m, rep=rep, fold=k, p=p, vars=",".join(v), added=v[-1], **nested.metrics(yte, pred)))
    return out


if __name__ == "__main__":
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    d = nested.load()
    jobs = []
    for dn, (b, s) in nested.DATASETS.items():
        sub = d[d.VARIE == b] if b else d
        sub = sub[sub.SEXO == s] if s else sub
        sub = sub.reset_index(drop=True)
        for r in range(reps):
            for k, (a, t) in enumerate(StratifiedKFold(10, shuffle=True, random_state=2026 + r).split(sub, sub.CELL)):
                jobs.append((dn, r, k, a, t, sub))
    res = Parallel(n_jobs=nested.JOBS, verbose=2)(delayed(one)(*j) for j in jobs)
    os.makedirs("out", exist_ok=True)
    pd.DataFrame([x for o in res for x in o]).to_csv("out/curve_predictors.csv", index=False)
    print("done")
