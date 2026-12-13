import json, numpy as np, pandas as pd
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from nested import load, clean, models, DATASETS, Z, metrics

full = load()
rows = []
for name in ["K'ara males", "K'ara females", "Ch'acu males", "Ch'acu females"]:
    breed, sex = DATASETS[name]
    sub = full[(full.VARIE == breed) & (full.SEXO == sex)].reset_index(drop=True)
    data, _, _ = clean(sub, sub, ref=full)
    est, grid = models(len(Z), 1)["ENet"]
    cv = list(StratifiedKFold(5, shuffle=True, random_state=1).split(data, data.CELL))
    fit = GridSearchCV(est, grid, cv=cv, scoring="neg_root_mean_squared_error").fit(data[Z], data.PEVI.values)
    best = fit.best_estimator_
    zero = pd.DataFrame(np.zeros((1, len(Z))), columns=Z)
    unit = pd.DataFrame(np.eye(len(Z)), columns=Z)
    b0 = float(np.ravel(best.predict(zero))[0])
    b = np.ravel(best.predict(unit)) - b0
    manual = round(b0, 2) + data[Z].to_numpy() @ np.round(b, 3)
    rows.append(dict(dataset=name, intercept=round(b0, 2), **dict(zip(Z, np.round(b, 3))),
                     max_rounding=float(np.abs(manual - best.predict(data[Z])).max()),
                     fit_RMSE=metrics(data.PEVI.values, manual)["RMSE"], params=json.dumps({k[-8:]: str(v) for k, v in fit.best_params_.items()})))
out = pd.DataFrame(rows)
out.to_csv("out/enet_equations.csv", index=False)
print(out.T.to_string())
