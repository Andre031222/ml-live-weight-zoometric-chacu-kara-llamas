import numpy as np, pandas as pd
from sklearn.model_selection import StratifiedKFold, StratifiedGroupKFold
from nested import load, similar_groups, SmearedAllometric, DATASETS, metrics

d = load()
d["GRP"] = similar_groups(d, 2)
rows = []
for name in ["K'ara males", "K'ara females", "Ch'acu males", "Ch'acu females"]:
    breed, sex = DATASETS[name]
    s = d[(d.VARIE == breed) & (d.SEXO == sex)].reset_index(drop=True)
    cell = pd.factorize(s.CELL)[0]
    for scheme in ("random", "grouped"):
        err = []
        for rep in range(10):
            cv = StratifiedKFold(10, shuffle=True, random_state=2026 + rep).split(s, cell) if scheme == "random" else StratifiedGroupKFold(10, shuffle=True, random_state=2026 + rep).split(s, cell, s.GRP)
            for a, t in cv:
                m = SmearedAllometric().fit(s.loc[a, ["PETO"]], s.PEVI.values[a])
                err.append(metrics(s.PEVI.values[t], m.predict(s.loc[t, ["PETO"]]))["RMSE"])
        rows.append((name, scheme, np.mean(err)))
out = pd.DataFrame(rows, columns=["dataset", "scheme", "RMSE"])
out.to_csv("out/girth_grouped.csv", index=False)
print(out.round(2).to_string())
