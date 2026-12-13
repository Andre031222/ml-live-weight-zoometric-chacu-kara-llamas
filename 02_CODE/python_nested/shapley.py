import sys, numpy as np, pandas as pd
from joblib import Parallel, delayed
from sklearn.model_selection import StratifiedKFold
from nested import load, clean, DATASETS, Z, JOBS
from curve import BEST, fit_model

N_PERM = int(sys.argv[1]) if len(sys.argv) > 1 else 200


def shapley(predict, x, background, rng):
    p = x.shape[1]
    phi = np.zeros(x.shape)
    rows = np.arange(len(x))
    for _ in range(N_PERM):
        order = rng.permuted(np.tile(np.arange(p), (len(x), 1)), axis=1)
        current = background[rng.integers(len(background), size=len(x))].copy()
        previous = np.ravel(predict(current))
        for step in range(p):
            j = order[:, step]
            current[rows, j] = x[rows, j]
            new = np.ravel(predict(current))
            phi[rows, j] += new - previous
            previous = new
    return phi / N_PERM


def one(name, fold, train, test, data, full):
    ref = full[~full.NRO.isin(data.iloc[test].NRO)]
    tr, te, _ = clean(data.iloc[train], data.iloc[test], ref=ref)
    model = fit_model(BEST[name], tr[Z], tr.PEVI.values, fold, tr.CELL.values)
    predict = lambda v: model.predict(pd.DataFrame(v, columns=Z))
    phi = shapley(predict, te[Z].to_numpy(float), tr[Z].to_numpy(float), np.random.default_rng(2026 + fold))
    return [dict(dataset=name, model=BEST[name], NRO=int(n), variable=v, value=float(te.iloc[i][v]), shap=float(phi[i, j]))
            for i, n in enumerate(te.NRO) for j, v in enumerate(Z)]


if __name__ == "__main__":
    full = load()
    jobs = []
    for name, (breed, sex) in DATASETS.items():
        s = full[full.VARIE == breed] if breed else full
        s = (s[s.SEXO == sex] if sex else s).reset_index(drop=True)
        for k, (a, t) in enumerate(StratifiedKFold(10, shuffle=True, random_state=2026).split(s, s.CELL)):
            jobs.append((name, k, a, t, s, full))
    out = pd.DataFrame([r for o in Parallel(n_jobs=JOBS)(delayed(one)(*j) for j in jobs) for r in o])
    out.to_csv("out/shap_values.csv", index=False)
    s = out.assign(a=out["shap"].abs()).groupby(["dataset", "model", "variable"]).a.mean().rename("mean_abs_shap").reset_index()
    s.to_csv("out/shap_summary.csv", index=False)
    print(s.pivot(index="variable", columns="dataset", values="mean_abs_shap").round(2).to_string())
