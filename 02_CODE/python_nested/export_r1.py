import pathlib, shutil, pandas as pd

base = pathlib.Path(__file__).resolve().parents[2] / "03_RESULTS" / "nested_2026-12-11"
out = base / "csv"
out.mkdir(parents=True, exist_ok=True)

for tag in ["A", "B", "C", "C_no139", "C_loao", "C_thr5", "C_thr6", "C_thr1e9", "C_grp1", "C_grp2"]:
    src = pathlib.Path("out") / f"nested_{tag}.pkl"
    if not src.exists():
        continue
    r = pd.DataFrame(pd.read_pickle(src)["rows"])
    r.drop(columns=["oof", "params"]).to_csv(out / f"folds_{tag}.csv", index=False)
    if tag == "C":
        o = pd.DataFrame([(d, m, rep, n, y, p) for d, m, rep, oo in zip(r.dataset, r.model, r.rep, r.oof) for (n, y, p) in oo],
                         columns=["dataset", "model", "rep", "NRO", "obs", "pred"])
        o.groupby(["dataset", "model", "NRO"]).agg(obs=("obs", "first"), pred=("pred", "mean")).reset_index().to_csv(out / "oof_C.csv", index=False)
    if tag == "C_loao":
        o = pd.DataFrame([(d, m, k + 1, n, y, p) for d, m, k, oo in zip(r.dataset, r.model, r.fold, r.oof) for (n, y, p) in oo],
                         columns=["dataset", "model", "age_out", "NRO", "obs", "pred"])
        o.to_csv(out / "oof_C_loao.csv", index=False)

for f in ["cv_summary_C.csv", "per_age_errors.csv", "bland_altman_calibration.csv", "strategies.csv", "outliers_infold.csv",
          "ann_hyperparams.csv", "permutation_importance.csv", "best_models.json", "curve_predictors.csv", "enet_equations.csv", "girth_grouped.csv", "shap_values.csv", "shap_summary.csv"]:
    if (pathlib.Path("out") / f).exists():
        shutil.copy(pathlib.Path("out") / f, base / f)
print("ok", sorted(p.name for p in out.iterdir()))
