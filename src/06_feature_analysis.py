"""Análise descritiva das 15 características (diagnóstico; não escolhe nada)."""
import pandas as pd

import config

df = pd.read_csv(config.FEATURES_DIR / "features.csv")
cols = [c for c in df.columns if c.startswith(("glcm_", "lbp_"))]

train = df[df["split"] == "train"]
normal = train[train["label"] == 0][cols]
pneumo = train[train["label"] == 1][cols]

tab_classe = pd.DataFrame({
    "normal_media": normal.mean(), "normal_dp": normal.std(),
    "pneumonia_media": pneumo.mean(), "pneumonia_dp": pneumo.std(),
}).round(4)

tab_pasta = df.groupby("split")[cols].mean().T[list(config.SPLITS)].round(4)

linhas = [
    f"Treino: {len(normal)} normais e {len(pneumo)} com pneumonia",
    f"Imagens por pasta: {df.groupby('split').size()[list(config.SPLITS)].to_dict()}",
    "\nMédia e desvio-padrão por classe (só treino):",
    tab_classe.to_string(),
    "\nMédia por pasta (treino, validação e teste):",
    tab_pasta.to_string(),
]
print("\n".join(linhas))
(config.FEATURES_DIR / "feature_analysis.txt").write_text("\n".join(linhas), encoding="utf-8")