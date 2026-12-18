"""04_final_test.py: avaliação final no teste. Bloco 1: dados."""
import pandas as pd

from config import FEATURES_DIR, CV_DIR, RESULTS_DIR, RANDOM_SEED

# Pasta de saída deste script
TEST_DIR = RESULTS_DIR / "test"
TEST_DIR.mkdir(parents=True, exist_ok=True)

# Colunas que não são características
META_COLS = ["path", "split", "label", "patient_id"]

# Tabela completa de características (5.856 linhas)
df = pd.read_csv(FEATURES_DIR / "features.csv")
feature_cols = [c for c in df.columns if c not in META_COLS]

# Desenvolvimento = treino + validação; teste separado
dev = df[df["split"] != "test"].reset_index(drop=True)
test = df[df["split"] == "test"].reset_index(drop=True)

# Conferências contra os números do md
assert len(feature_cols) == 15, len(feature_cols)
assert len(dev) == 5232, len(dev)
assert len(test) == 624, len(test)
assert dev["patient_id"].nunique() == 3669, dev["patient_id"].nunique()
assert test["patient_id"].nunique() == 428, test["patient_id"].nunique()
assert not set(dev["patient_id"]) & set(test["patient_id"])

import ast

from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

# Colunas de cada conjunto de características
SUBSETS = {
    "GLCM": [c for c in feature_cols if c.startswith("glcm_")],
    "LBP": [c for c in feature_cols if c.startswith("lbp_")],
    "combinado": feature_cols,
}
assert [len(v) for v in SUBSETS.values()] == [5, 10, 15]

best = pd.read_csv(CV_DIR / "grid_best.csv")
y_dev = dev["label"].to_numpy()

# Tabela de predições: uma linha por imagem do teste
pred = test[["path", "patient_id", "label"]].copy()

for _, row in best.iterrows():
    params = ast.literal_eval(row["params"])
    cols = SUBSETS[row["conjunto"]]
    nome = row["modelo"].replace(" - ", "_").lower()  # ex.: svm_combinado

    if row["classificador"] == "SVM":
        model = Pipeline([
            ("scaler", StandardScaler()),
            ("svm", SVC(kernel="rbf", class_weight="balanced", **params)),
        ])
    else:
        model = RandomForestClassifier(
            class_weight="balanced", random_state=RANDOM_SEED, n_jobs=-1, **params
        )

    # Retreino no conjunto unificado e predição única no teste
    model.fit(dev[cols], y_dev)
    if row["classificador"] == "SVM":
        pred[f"{nome}_score"] = model.decision_function(test[cols])
    else:
        pred[f"{nome}_score"] = model.predict_proba(test[cols])[:, 1]
    pred[f"{nome}_pred"] = model.predict(test[cols])
    print(nome, params, "ok")

pred.to_csv(TEST_DIR / "predictions.csv", index=False)
print(pred.shape)

from sklearn.metrics import roc_auc_score, confusion_matrix

# Nomes dos modelos, lidos das colunas "<nome>_score"
MODELOS = [c[:-6] for c in pred.columns if c.endswith("_score")]
y_test = pred["label"].to_numpy()


def metricas(y, score, y_hat):
    """Métricas de um modelo, com pneumonia (1) como classe positiva."""
    tn, fp, fn, tp = confusion_matrix(y, y_hat, labels=[0, 1]).ravel()
    return {
        "sensibilidade": tp / (tp + fn),
        "especificidade": tn / (tn + fp),
        "auc": roc_auc_score(y, score),
        "acuracia": (tp + tn) / (tp + tn + fp + fn),
        "tn": tn, "fp": fp, "fn": fn, "tp": tp,
    }


linhas = []
for nome in MODELOS:
    m = metricas(
        y_test,
        pred[f"{nome}_score"].to_numpy(),
        pred[f"{nome}_pred"].to_numpy(),
    )
    linhas.append({"modelo": nome, **m})

pontual = pd.DataFrame(linhas)
pontual.to_csv(TEST_DIR / "test_point_metrics.csv", index=False)
pontual[["modelo", "tn", "fp", "fn", "tp"]].to_csv(
    TEST_DIR / "confusion_matrices.csv", index=False
)
print(pontual.round(4).to_string(index=False))

import numpy as np

N_BOOT = 1000
rng = np.random.default_rng(RANDOM_SEED)

# Posições (em pred) das imagens de cada paciente
idx_por_paciente = {
    pid: g.index.to_numpy() for pid, g in pred.groupby("patient_id")
}
ids_unicos = np.array(sorted(idx_por_paciente))
assert len(ids_unicos) == 428

scores = {n: pred[f"{n}_score"].to_numpy() for n in MODELOS}
hats = {n: pred[f"{n}_pred"].to_numpy() for n in MODELOS}

boot = {n: [] for n in MODELOS}
descartadas = 0
for _ in range(N_BOOT):
    sorteados = rng.choice(ids_unicos, size=len(ids_unicos), replace=True)
    idx = np.concatenate([idx_por_paciente[p] for p in sorteados])
    y_b = y_test[idx]
    if len(np.unique(y_b)) < 2:
        descartadas += 1
        continue
    for n in MODELOS:
        boot[n].append(metricas(y_b, scores[n][idx], hats[n][idx]))

# Intervalos de 95% pelos percentis 2,5 e 97,5
MET_IC = ["sensibilidade", "especificidade", "auc", "acuracia"]
base = pontual.set_index("modelo")
linhas_ic = []
for n in MODELOS:
    df_b = pd.DataFrame(boot[n])
    linha = {"modelo": n}
    for m in MET_IC:
        inf, sup = np.percentile(df_b[m], [2.5, 97.5])
        linha[m] = base.loc[n, m]
        linha[f"{m}_ic_inf"] = inf
        linha[f"{m}_ic_sup"] = sup
    linhas_ic.append(linha)

final = pd.DataFrame(linhas_ic)
final.to_csv(TEST_DIR / "test_metrics.csv", index=False)
print(f"reamostragens válidas: {N_BOOT - descartadas}; descartadas: {descartadas}")
print(final.round(4).to_string(index=False))

import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve

# Rótulos legíveis (ex.: "SVM - combinado"), derivados do grid_best.csv
rotulos = dict(zip(best["modelo"].str.replace(" - ", "_").str.lower(), best["modelo"]))

CM = 1 / 2.54  # polegadas por centímetro
fig, ax = plt.subplots(figsize=(8.5 * CM, 7.5 * CM))

for n in MODELOS:
    fpr, tpr, _ = roc_curve(y_test, scores[n])
    destaque = n == "svm_combinado"
    rot = f"{rotulos[n]} ({base.loc[n, 'auc']:.3f})".replace(".", ",")
    ax.plot(fpr, tpr, lw=1.6 if destaque else 0.8, label=rot)

ax.plot([0, 1], [0, 1], "k--", lw=0.6)
ax.set_xlim(0, 1)
ax.set_ylim(0, 1.02)
ax.set_xlabel("1 − especificidade", fontsize=6)
ax.set_ylabel("Sensibilidade", fontsize=6)
ax.tick_params(labelsize=6)
ax.legend(fontsize=5.5, loc="lower right", title="Modelo (AUC)", title_fontsize=5.5)
from matplotlib.ticker import FuncFormatter
virgula = FuncFormatter(lambda v, _: f"{v:.1f}".replace(".", ","))
ax.xaxis.set_major_formatter(virgula)
ax.yaxis.set_major_formatter(virgula)
fig.tight_layout()
fig.savefig(TEST_DIR / "roc_curves.png", dpi=600)
plt.close(fig)

# Resumo em texto
with open(TEST_DIR / "test_summary.txt", "w", encoding="utf-8") as f:
    f.write(f"Teste: {len(test)} imagens, {len(ids_unicos)} pacientes\n")
    f.write(f"Desenvolvimento: {len(dev)} imagens\n")
    f.write(
        f"Bootstrap por paciente: {N_BOOT - descartadas} válidas, "
        f"{descartadas} descartadas, semente {RANDOM_SEED}\n\n"
    )
    f.write(final.round(4).to_string(index=False))

print(sorted(p.name for p in TEST_DIR.iterdir()))