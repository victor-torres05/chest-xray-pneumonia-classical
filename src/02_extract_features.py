"""Extrai GLCM (5) e LBP (10) de todas as imagens -> results/features/features.csv."""
import time

import numpy as np
import pandas as pd
from skimage.feature import graycomatrix, graycoprops, local_binary_pattern

import config
from patient_ids import patient_id
from preprocessing import preprocess


def glcm_features(img):
    q = (img // (256 // config.GLCM_LEVELS)).astype(np.uint8)  # 0-255 -> 0-31
    glcm = graycomatrix(q, distances=config.GLCM_DISTANCES, angles=config.GLCM_ANGLES,
                        levels=config.GLCM_LEVELS, symmetric=True, normed=True)
    return [graycoprops(glcm, p)[0, :].mean() for p in config.GLCM_PROPS]


def lbp_features(img):
    lbp = local_binary_pattern(img, P=config.LBP_P, R=config.LBP_R, method="uniform")
    n_bins = config.LBP_P + 2
    hist, _ = np.histogram(lbp, bins=n_bins, range=(0, n_bins))
    return hist / hist.sum()


lbp_names = [f"lbp_{i}" for i in range(config.LBP_P + 2)]
glcm_names = [f"glcm_{p}" for p in config.GLCM_PROPS]
rows = []
start = time.time()

for split in config.SPLITS:
    for cls in config.CLASSES:
        folder = config.DATA_DIR / split / cls
        files = sorted(p for p in folder.iterdir() if p.suffix.lower() in config.IMAGE_EXTENSIONS)
        for path in files:
            img = preprocess(path)
            row = {"path": path.relative_to(config.DATA_DIR).as_posix(), "split": split,
                   "label": int(cls == "PNEUMONIA"), "patient_id": patient_id(path.name, cls)}
            row.update(zip(glcm_names, glcm_features(img)))
            row.update(zip(lbp_names, lbp_features(img)))
            rows.append(row)
            if len(rows) % 500 == 0:
                print(f"{len(rows)} imagens...", flush=True)

df = pd.DataFrame(rows)
config.FEATURES_DIR.mkdir(parents=True, exist_ok=True)
df.to_csv(config.FEATURES_DIR / "features.csv", index=False)

feat = df[glcm_names + lbp_names]
lines = [
    f"Imagens: {len(df)}; colunas: {df.shape[1]} ({feat.shape[1]} de características)",
    f"NaN nas características: {int(feat.isna().sum().sum())}",
    f"Imagens por pasta e rótulo:\n{df.groupby(['split', 'label']).size().to_string()}",
    f"Soma do histograma LBP (mín / máx): {df[lbp_names].sum(axis=1).min():.6f} / {df[lbp_names].sum(axis=1).max():.6f}",
    f"Resumo GLCM:\n{df[glcm_names].describe().loc[['min', 'mean', 'max']].round(4).to_string()}",
    f"Tempo: {time.time() - start:.0f} s",
]
print("\n".join(lines))
(config.FEATURES_DIR / "extraction_summary.txt").write_text("\n".join(lines), encoding="utf-8")