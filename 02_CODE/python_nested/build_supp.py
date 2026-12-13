import pandas as pd, json
from nested import load, DATASETS, Z
R = "../../03_RESULTS/nested_2026-12-11/csv/"
DS = list(DATASETS)
f = lambda x: f"{x:.2f}"
m = lambda n: pd.read_csv(R + f"folds_C{n}.csv").groupby(["dataset", "model"]).RMSE.mean().unstack()
def tabla(label, caption, cols, head, rows, size="\\scriptsize"):
    return "\\begin{table}[!htbp]\n\\centering\n\\caption{" + caption + "}\n\\label{" + label + "}\n" + size + "\n\\setlength{\\tabcolsep}{3pt}\n\\begin{tabular}{@{}" + cols + "@{}}\n\\toprule\n" + head + " \\\\\n\\midrule\n" + "\n".join(r + " \\\\" for r in rows) + "\n\\bottomrule\n\\end{tabular}\n\\end{table}"
d = load()
g = d.groupby(["VARIE", "SEXO", "EDAD"]).PEVI.agg(["count", "mean", "std", "min", "max"]).reset_index()
g["cv"] = 100 * g["std"] / g["mean"]
g = g.sort_values(["VARIE", "SEXO", "EDAD"], ascending=[False, False, True])
s1 = tabla("tab:s_cells", "Live weight (kg) within each breed $\\times$ sex $\\times$ age cell, as recorded: number of animals, mean, standard deviation (SD), range and coefficient of variation (CV).", "lllcccccc",
           "Breed & Sex & Age (years) & $n$ & Mean & SD & Min & Max & CV (\\%)",
           [f"{r.VARIE} & {r.SEXO} & {r.EDAD} & {r['count']} & {r['mean']:.1f} & {r['std']:.2f} & {r['min']:.1f} & {r['max']:.1f} & {r.cv:.1f}" for _, r in g.iterrows()])
a, e = m(""), m("_loao")
rows = []
for k in DS:
    b = a.loc[k].idxmin(); be = e.loc[k].idxmin(); rk = int(e.loc[k].rank()[b])
    rows.append(f"{k} & {b} & {f(a.loc[k, b])} & {f(e.loc[k, b])} & {rk} & {be} & {f(a.loc[k, be])} & {f(e.loc[k, be])}")
s2 = tabla("tab:s_loao", "Mean RMSE (kg) under random outer folds and with one whole age class held out as the test fold (leave-one-age-out). Left: best model under random folds and its rank among the eleven models when an age is held out. Right: best model when an age is held out.", "llccclcc",
           " & \\multicolumn{4}{c}{Best with random folds} & \\multicolumn{3}{c}{Best with age held out} \\\\\n\\cmidrule(lr){2-5}\\cmidrule(lr){6-8}\nDataset & Model & Random & Age out & Rank & Model & Random & Age out", rows)
n = m("_no139")
rows = []
for k in [x for x in DS if x in n.index]:
    b = a.loc[k].idxmin(); bn = n.loc[k].idxmin()
    rows.append(f"{k} & {b} & {f(a.loc[k, b])} & {f(n.loc[k, b])} & {bn} & {f(n.loc[k, bn])}")
s3 = tabla("tab:s_139", "Mean RMSE (kg) of the best models with and without record 139 (10-fold cross-validation repeated 10 times). Only the datasets that contain this animal are shown.", "llcclc",
           " & \\multicolumn{3}{c}{Best with record 139} & \\multicolumn{2}{c}{Best without record 139} \\\\\n\\cmidrule(lr){2-4}\\cmidrule(lr){5-6}\nDataset & Model & With & Without & Model & Without", rows)
t = {z: pd.read_csv(R + f"folds_C{s}.csv").groupby(["dataset", "model"]).RMSE.mean() for z, s in [("5", "_thr5"), ("6", "_thr6"), ("none", "_thr1e9")]}
bm = json.load(open("../../03_RESULTS/nested_2026-12-11/best_models.json"))
c3 = pd.read_csv(R + "folds_C.csv"); c3 = c3[c3.rep < 3].groupby(["dataset", "model"]).RMSE.mean()
rows = []
for k in DS:
    b = bm[k]
    rows.append(f"{k} ({b}) & {f(t['5'].loc[(k, b)])} & {f(t['6'].loc[(k, b)])} & {f(c3.loc[(k, b)])} & {f(t['none'].loc[(k, b)])}")
s4 = tabla("tab:s_z", "Mean RMSE (kg) of the best model of each dataset under four thresholds of the robust $|z|$ rule used to flag and correct implausible values inside each training fold (10-fold cross-validation repeated 3 times with the same folds; $|z|>8$ is the rule used in the main analysis).", "lcccc",
           "Dataset (model) & $|z|>5$ & $|z|>6$ & $|z|>8$ & None", rows)
g1, g2 = m("_grp1"), m("_grp2")
rows = [f"{k} & {f(c3.loc[k].min())} ({c3.loc[k].idxmin()}) & {f(g1.loc[k].min())} ({g1.loc[k].idxmin()}) & {f(g2.loc[k].min())} ({g2.loc[k].idxmin()}) & {f(c3.loc[(k, 'MLR')])} & {f(g1.loc[k, 'MLR'])} & {f(g2.loc[k, 'MLR'])}" for k in DS]
s5 = tabla("tab:s_grp", "Mean nested RMSE (kg) when animals of the same cell with similar measurements are kept in the same fold. Two animals were linked when none of their twelve measurements differed by more than 1~cm or 2~cm, and linked animals formed one group in the outer and inner folds (10-fold cross-validation repeated 3 times; lowest RMSE among the eleven models, with the model in parentheses, and MLR as reference).", "lcccccc",
           " & \\multicolumn{3}{c}{Best model} & \\multicolumn{3}{c}{MLR} \\\\\n\\cmidrule(lr){2-4}\\cmidrule(lr){5-7}\nDataset & Random & 1 cm & 2 cm & Random & 1 cm & 2 cm", rows)
q = pd.read_csv("../../03_RESULTS/nested_2026-12-11/enet_equations.csv").set_index("dataset")
terms = [c for c in q.columns if c in ["intercept"] + Z]
rows = [("Intercept" if c == "intercept" else c) + "".join(f" & ${q.loc[k, c]:.2f}$" if c == "intercept" else f" & ${q.loc[k, c] + 0:.3f}$" for k in q.index) for c in terms]
rows[-1] += " \\\\\n\\midrule\nRMSE, random folds" + "".join(f" & {f(a.loc[k, 'ENet'])}" for k in q.index)
rows.append("RMSE, similar animals grouped (2 cm)" + "".join(f" & {f(g2.loc[k, 'ENet'])}" for k in q.index))
rows.append("RMSE, age class held out" + "".join(f" & {f(e.loc[k, 'ENet'])}" for k in q.index))
s6 = tabla("tab:s_enet", "Elastic net equations for live weight (kg) from the twelve measurements (cm), fitted to all animals of each breed and sex. Live weight is the intercept plus the sum of each coefficient multiplied by its measurement. Single coefficients should not be interpreted, because the measurements are strongly correlated. RMSE (kg) is the nested cross-validated error of the elastic net.", "lcccc",
           "Term & " + " & ".join(q.index), rows)
open("supp_tables.tex", "w").write("\n\n".join([s1, s2, s3, s4, s5, s6]) + "\n")
print(open("supp_tables.tex").read())
