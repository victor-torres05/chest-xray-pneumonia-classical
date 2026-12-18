"""Histograma de tons de cinza antes e depois do CLAHE, para a imagem normal da Figura 1."""
import matplotlib
matplotlib.use("Agg")  # só salva arquivo, sem abrir janela
import matplotlib.pyplot as plt
import numpy as np

import config
from preprocessing import load_resized, preprocess

# Mesma imagem normal da Figura 1 (caminho impresso por 05_preprocessing_figure.py)
caminho = config.DATA_DIR / "train/NORMAL/IM-0297-0001.jpeg"

antes = load_resized(caminho)   # cinza 256 x 256, sem CLAHE
depois = preprocess(caminho)    # cinza 256 x 256, com CLAHE

# Contagem de pixels por tom de cinza (256 tons, de 0 a 255)
cont_antes = np.bincount(antes.ravel(), minlength=256)
cont_depois = np.bincount(depois.ravel(), minlength=256)

# Resumo em números, para descrever o gráfico sem adivinhar
for nome, img in (("antes (cinza 256x256)", antes), ("depois (CLAHE)", depois)):
    p1, p99 = np.percentile(img, [1, 99])
    print(f"{nome}: dtype {img.dtype}, forma {img.shape}, mín {img.min()}, máx {img.max()}, "
          f"média {img.mean():.1f}, desvio-padrão {img.std():.1f}, percentis 1/99: {p1:.0f}/{p99:.0f}")

fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
for ax, cont, titulo in zip(axes, (cont_antes, cont_depois), ("Antes do CLAHE", "Depois do CLAHE")):
    ax.bar(np.arange(256), cont, width=1.0, color="0.25")
    ax.set_title(titulo, fontsize=14)
    ax.set_xlabel("Tom de cinza (0 = preto, 255 = branco)", fontsize=12)
    ax.set_xlim(0, 255)
axes[0].set_ylabel("Número de pixels", fontsize=12)
fig.tight_layout()

saida = config.RESULTS_DIR / "figures"
saida.mkdir(parents=True, exist_ok=True)
fig.savefig(saida / "histogram_clahe.png", dpi=200)
print("Figura salva em", saida / "histogram_clahe.png")