"""Busca em grade dos 6 modelos sobre as partições fixas de results/cv/folds.csv."""
import itertools
import time

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

import config

# Treino + validação com a partição de cada imagem (o teste não entra)
df = pd.read_csv(config.FEATURES_DIR / "features.csv").merge(
    pd.read_csv(config.CV_DIR / "folds.csv"), on="path", how="inner")
assert len(df) == 5232, "Número de imagens inesperado após juntar com folds.csv"

glcm = [c for c in df.columns if c.startswith("glcm_")]
lbp = [c for c in df.columns if c.startswith("lbp_")]
conjuntos = {"GLCM": glcm, "LBP": lbp, "combinado": glcm + lbp}
y = df["label"].to_numpy()
fold = df["fold"].to_numpy()

# Grades do md, da combinação mais simples para a mais complexa (vale no desempate)
grade_svm = [{"C": C, "gamma": g} for C, g in itertools.product([0.1, 1, 10, 100], [0.001, 0.01, 0.1, 1])]
grade_rf = [{"n_estimators": n, "max_depth": d} for n, d in itertools.product([100, 300, 500], [5, 10, None])]


def criar(clf, p):
    if clf == "SVM":
        return make_pipeline(StandardScaler(), SVC(kernel="rbf", class_weight="balanced", **p))
    return RandomForestClassifier(class_weight="balanced", random_state=config.RANDOM_SEED, n_jobs=-1, **p)


def escore(clf, modelo, X):
    if clf == "SVM":
        return modelo.decision_function(X)
    return modelo.predict_proba(X)[:, 1]


rows = []
total = len(conjuntos) * (len(grade_svm) + len(grade_rf))
inicio = time.time()
config.CV_DIR.mkdir(parents=True, exist_ok=True)

for nome, cols in conjuntos.items():
    X = df[cols].to_numpy()
    for clf, grade in (("SVM", grade_svm), ("RF", grade_rf)):
        for p in grade:
            aucs = []
            for k in range(config.CV_FOLDS):
                tr, va = fold != k, fold == k
                modelo = criar(clf, p)
                modelo.fit(X[tr], y[tr])
                aucs.append(roc_auc_score(y[va], escore(clf, modelo, X[va])))
            row = {"modelo": f"{clf} - {nome}", "classificador": clf, "conjunto": nome, "params": str(p)}
            row.update({f"auc_{k}": a for k, a in enumerate(aucs)})
            row["auc_media"] = float(np.mean(aucs))
            row["auc_dp"] = float(np.std(aucs, ddof=1))
            rows.append(row)
            pd.DataFrame(rows).to_csv(config.CV_DIR / "grid_all.csv", index=False)
            print(f"[{len(rows)}/{total}] {row['modelo']} {p} AUC={row['auc_media']:.4f} "
                  f"({time.time() - inicio:.0f} s)", flush=True)

todos = pd.DataFrame(rows)
# idxmax devolve a primeira linha em caso de empate; como as grades estão da mais simples
# para a mais complexa, o empate fica com a combinação mais simples
melhores = todos.loc[todos.groupby("modelo")["auc_media"].idxmax()]
melhores = melhores.sort_values("auc_media", ascending=False).reset_index(drop=True)
melhores.to_csv(config.CV_DIR / "grid_best.csv", index=False)

tabela = melhores[["modelo", "params", "auc_media", "auc_dp"]].copy()
tabela[["auc_media", "auc_dp"]] = tabela[["auc_media", "auc_dp"]].round(4)
linhas = [
    f"Configurações avaliadas: {len(todos)} (x {config.CV_FOLDS} partições); tempo: {time.time() - inicio:.0f} s",
    "\nMelhor configuração de cada modelo (AUC média ± dp das 5 partições, validação cruzada):",
    tabela.to_string(),
    f"\nMelhor modelo geral: {melhores.loc[0, 'modelo']} {melhores.loc[0, 'params']}",
]
print("\n".join(linhas))
(config.CV_DIR / "grid_summary.txt").write_text("\n".join(linhas), encoding="utf-8")