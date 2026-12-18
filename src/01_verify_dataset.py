"""Verifica o dataset (Kaggle: Chest X-Ray Images (Pneumonia)) e imprime um resumo curto.

Responde às pendências do estado do projeto:
- contagem de imagens por pasta e por classe (5.856 x 5.863);
- ID de paciente (pneumonia: person{N}; normais: IM-{N}) e contagem de pacientes;
- pacientes repetidos entre treino, validação e teste (vazamento);
- formato, canais, tipo de dado e dimensões das imagens.
Uso: python src/01_verify_dataset.py
"""
import re
import statistics
from collections import Counter

import cv2

import config

# Padrões de ID no nome do arquivo (re.search acha o padrão em qualquer posição,
# o que cobre também normais do tipo "NORMAL2-IM-1427-0001.jpeg")
PNEUMONIA_ID = re.compile(r"person(\d+)_(bacteria|virus)_", re.IGNORECASE)
NORMAL_ID = re.compile(r"(NORMAL\d*-)?IM-(\d+)", re.IGNORECASE)  # grupo 1 = série "NORMAL2-", se houver

# Valores de referência registrados no estado do projeto (Kermany et al., 2018a)
EXPECTED_TOTAL_KAGGLE_DESCRIPTION = 5863
EXPECTED_TRAIN_VAL = {"NORMAL": 1349, "PNEUMONIA": 3883, "bacteria": 2538, "virus": 1345}

lines = []  # tudo que for impresso também é guardado, para salvar em arquivo


def log(text=""):
    print(text)
    lines.append(text)


def list_images(split, cls):
    """Lista os arquivos de imagem de data/raw/<split>/<cls>/ em ordem alfabética."""
    folder = config.DATA_DIR / split / cls
    if not folder.is_dir():
        raise FileNotFoundError(f"Pasta não encontrada: {folder}")
    return sorted(p for p in folder.iterdir() if p.suffix.lower() in config.IMAGE_EXTENSIONS)


def parse_patient(name, cls):
    """Devolve (id_do_paciente, subtipo) a partir do nome do arquivo; (None, None) se não casar."""
    if cls == "PNEUMONIA":
        m = PNEUMONIA_ID.search(name)
        # prefixo da classe evita confundir person12 com IM-12
        # o subtipo (bacteria/virus) entra na chave: as duas numerações person{N} podem ser independentes
        return (f"PNEUMONIA-{m.group(2).lower()}-{m.group(1)}", m.group(2).lower()) if m else (None, None)
    m = NORMAL_ID.search(name)
    # a série (IM- ou NORMAL2-IM-) entra na chave: IM-0117 e NORMAL2-IM-0117 não são o mesmo paciente
    series = (m.group(1) or "").rstrip("-").upper() or "IM" if m else None
    return (f"NORMAL-{series}-{m.group(2)}", None) if m else (None, None)


counts = {}                  # (split, classe) -> nº de imagens
patients = {}                # (split, classe) -> conjunto de pacientes
patients_by_split = {s: set() for s in config.SPLITS}
subtypes = Counter()         # bacteria/virus (só treino + validação)
images_per_patient = Counter()  # (pasta, paciente) -> nº de imagens
no_id = []                   # arquivos cujo nome não casou com o padrão de ID
unreadable = []              # arquivos que o OpenCV não conseguiu abrir
channels, dtypes, exts = Counter(), Counter(), Counter()
heights, widths = [], []

for split in config.SPLITS:
    for cls in config.CLASSES:
        files = list_images(split, cls)
        counts[(split, cls)] = len(files)
        ids = set()
        for path in files:
            exts[path.suffix.lower()] += 1
            pid, subtype = parse_patient(path.name, cls)
            if pid is None:
                no_id.append(str(path.relative_to(config.DATA_DIR)))
            else:
                ids.add(pid)
                patients_by_split[split].add(pid)
                images_per_patient[(split, pid)] += 1
            if subtype and split in ("train", "val"):
                subtypes[subtype] += 1
            # IMREAD_UNCHANGED mantém canais e tipo originais (sem converter para cinza)
            img = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
            if img is None:
                unreadable.append(str(path.relative_to(config.DATA_DIR)))
                continue
            h, w = img.shape[:2]
            heights.append(h)
            widths.append(w)
            channels[1 if img.ndim == 2 else img.shape[2]] += 1
            dtypes[str(img.dtype)] += 1
        patients[(split, cls)] = ids

total = sum(counts.values())
log("== Imagens por pasta (normal / pneumonia / total) ==")
for split in config.SPLITS:
    n, p = counts[(split, "NORMAL")], counts[(split, "PNEUMONIA")]
    log(f"{split}: {n} / {p} / {n + p}")
log(f"Total: {total} (descrição do Kaggle: {EXPECTED_TOTAL_KAGGLE_DESCRIPTION}; diferença: "
    f"{EXPECTED_TOTAL_KAGGLE_DESCRIPTION - total})")

tv_n = counts[("train", "NORMAL")] + counts[("val", "NORMAL")]
tv_p = counts[("train", "PNEUMONIA")] + counts[("val", "PNEUMONIA")]
log(f"Treino+validação: normal {tv_n} (ref. {EXPECTED_TRAIN_VAL['NORMAL']}), "
    f"pneumonia {tv_p} (ref. {EXPECTED_TRAIN_VAL['PNEUMONIA']}), "
    f"bacteriana {subtypes['bacteria']} (ref. {EXPECTED_TRAIN_VAL['bacteria']}), "
    f"viral {subtypes['virus']} (ref. {EXPECTED_TRAIN_VAL['virus']})")

log("\n== Pacientes (normal / pneumonia / total) ==")
for split in config.SPLITS:
    n, p = len(patients[(split, "NORMAL")]), len(patients[(split, "PNEUMONIA")])
    log(f"{split}: {n} / {p} / {len(patients_by_split[split])}")
all_patients = set().union(*patients_by_split.values())
log(f"Pacientes únicos (ID no nome do arquivo): {len(all_patients)}")
log(f"Arquivos sem ID reconhecido: {len(no_id)}" + (f" (ex.: {no_id[:3]})" if no_id else ""))

log("\n== Vazamento: pacientes em mais de uma pasta ==")
for a, b in (("train", "val"), ("train", "test"), ("val", "test")):
    shared = patients_by_split[a] & patients_by_split[b]
    by_kind = Counter(p.split("-")[0] if p.startswith("NORMAL") else p.split("-")[1] for p in shared)
    log(f"{a} e {b}: {len(shared)} (normal: {by_kind['NORMAL']}, bacteriana: {by_kind['bacteria']}, "
        f"viral: {by_kind['virus']})" + (f" ex.: {sorted(shared)[:3]}" if shared else ""))

log("\n== Imagens por paciente (para decidir se a validação cruzada precisa agrupar por paciente) ==")
for split in config.SPLITS:
    sizes = [n for (s, _), n in images_per_patient.items() if s == split]
    multi = sum(1 for n in sizes if n > 1)
    log(f"{split}: {multi} de {len(sizes)} pacientes com mais de 1 imagem (máx. {max(sizes)})")

log("\n== Formato das imagens ==")
log(f"Extensões: {dict(exts)}")
log(f"Canais: {dict(channels)}")
log(f"Tipo de dado: {dict(dtypes)}")
log(f"Não lidas: {len(unreadable)}" + (f" (ex.: {unreadable[:3]})" if unreadable else ""))
if heights:
    log(f"Altura (mín / mediana / máx): {min(heights)} / {int(statistics.median(heights))} / {max(heights)}")
    log(f"Largura (mín / mediana / máx): {min(widths)} / {int(statistics.median(widths))} / {max(widths)}")
    small = sum(1 for h, w in zip(heights, widths) if min(h, w) < 256)
    log(f"Imagens com lado menor que 256 px (ampliadas no redimensionamento): {small}")

config.RESULTS_DIR.mkdir(parents=True, exist_ok=True)
(config.RESULTS_DIR / "dataset_verification.txt").write_text("\n".join(lines), encoding="utf-8")