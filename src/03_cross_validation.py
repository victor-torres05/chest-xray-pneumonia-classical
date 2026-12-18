"""Validação cruzada (esqueleto): cria as 5 partições, confere e roda um teste de fumaça."""
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

import config

# Só treino e validação (5.232 imagens); o teste não é carregado aqui
df = pd.read_csv(config.FEATURES_DIR / "features.csv")
df = df[df["split"].isin(["train", "val"])].reset_index(drop=True)
cols = [c for c in df.columns if c.startswith(("glcm_", "lbp_"))]
X = df[cols].to_numpy()
y = df["label"].to_numpy()
groups = df["patient_id"].to_numpy()

# Partições estratificadas pela classe e agrupadas por paciente
sgkf = StratifiedGroupKFold(n_splits=config.CV_FOLDS, shuffle=True, random_state=config.RANDOM_SEED)
df["fold"] = -1
for k, (_, idx_val) in enumerate(sgkf.split(X, y, groups)):
    df.loc[idx_val, "fold"] = k

# Conferências
assert (df["fold"] >= 0).all(), "Há imagens sem partição"
assert df.groupby("patient_id")["fold"].nunique().max() == 1, "Há paciente em duas partições"
resumo = df.groupby("fold").agg(imagens=("label", "size"), pacientes=("patient_id", "nunique"),
                                pct_pneumonia=("label", "mean"))
resumo["pct_pneumonia"] = (resumo["pct_pneumonia"] * 100).round(1)

# Teste de fumaça: um único SVM, só para ver se o fluxo roda
aucs = []
for k in range(config.CV_FOLDS):
    tr, va = (df["fold"] != k).to_numpy(), (df["fold"] == k).to_numpy()
    modelo = make_pipeline(StandardScaler(), SVC(kernel="rbf", C=1, gamma=0.01, class_weight="balanced"))
    modelo.fit(X[tr], y[tr])
    aucs.append(roc_auc_score(y[va], modelo.decision_function(X[va])))

config.CV_DIR.mkdir(parents=True, exist_ok=True)
df[["path", "fold"]].to_csv(config.CV_DIR / "folds.csv", index=False)

linhas = [
    f"Imagens usadas: {len(df)}; pacientes: {df['patient_id'].nunique()}",
    "Nenhum paciente em duas partições: OK; todas as imagens em exatamente uma partição: OK",
    "\nPor partição:", resumo.to_string(),
    "\nTeste de fumaça (SVM RBF, C=1, gamma=0,01, 15 características; NÃO é resultado final):",
    "AUC por partição: " + ", ".join(f"{a:.4f}" for a in aucs),
    f"AUC média ± dp: {np.mean(aucs):.4f} ± {np.std(aucs, ddof=1):.4f}",
]
print("\n".join(linhas))
(config.CV_DIR / "folds_summary.txt").write_text("\n".join(linhas), encoding="utf-8")