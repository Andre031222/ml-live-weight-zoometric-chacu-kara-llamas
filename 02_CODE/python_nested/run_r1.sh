#!/bin/zsh
set -e
cd "$(dirname "$0")"
M=MLR,Allometric,ENet,PLS,KNN,CART,RF,XGBoost,SVM,ANN,AdaBoost
B=KNN,ANN,AdaBoost,SVM
export LLAMAS_JOBS=${LLAMAS_JOBS:-6}
venv/bin/python nested.py C 10 $M
venv/bin/python nested.py A 3 $M
venv/bin/python nested.py B 3 $M
LLAMAS_TAG=_no139 LLAMAS_DROP=139 LLAMAS_DATASETS="Ch'acu|Ch'acu males|Pooled" venv/bin/python nested.py C 10 $M
LLAMAS_TAG=_loao LLAMAS_OUTER=age venv/bin/python nested.py C 1 $M
for t in 5 6 1e9; do LLAMAS_TAG=_thr$t LLAMAS_THR=$t venv/bin/python nested.py C 3 $B; done
for g in 1 2; do LLAMAS_TAG=_grp$g LLAMAS_GROUP=$g venv/bin/python nested.py C 3 $M; done
venv/bin/python summarize.py
venv/bin/python importance.py
venv/bin/python curve.py 3
venv/bin/python shapley.py 200
venv/bin/python field_enet.py
venv/bin/python field_girth.py
venv/bin/python export_r1.py
venv/bin/python build_supp.py
