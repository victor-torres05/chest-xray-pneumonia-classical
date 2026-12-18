"""Regra única de ID de paciente (a do 01_verify_dataset.py), usada em 01, 02, 03 e 04."""
import re

PNEUMONIA_ID = re.compile(r"person(\d+)_(bacteria|virus)_", re.IGNORECASE)
NORMAL_ID = re.compile(r"(NORMAL\d*-)?IM-(\d+)", re.IGNORECASE)  # grupo 1 = série "NORMAL2-", se houver


def parse_patient(name, cls):
    """Devolve (id_do_paciente, subtipo) a partir do nome do arquivo; (None, None) se não casar."""
    if cls == "PNEUMONIA":
        m = PNEUMONIA_ID.search(name)
        return (f"PNEUMONIA-{m.group(2).lower()}-{m.group(1)}", m.group(2).lower()) if m else (None, None)
    m = NORMAL_ID.search(name)
    series = (m.group(1) or "").rstrip("-").upper() or "IM" if m else None
    return (f"NORMAL-{series}-{m.group(2)}", None) if m else (None, None)


def patient_id(name, cls):
    """Só o ID; para o script se o nome não casar, em vez de seguir com ID errado."""
    pid, _ = parse_patient(name, cls)
    if pid is None:
        raise ValueError(f"Nome de arquivo sem ID reconhecido: {name} (classe {cls})")
    return pid


if __name__ == "__main__":
    import config  # verificação rápida: só lê nomes, não abre imagens

    por_pasta = {s: set() for s in config.SPLITS}
    por_classe = {c: set() for c in config.CLASSES}
    for s in config.SPLITS:
        for c in config.CLASSES:
            for p in (config.DATA_DIR / s / c).iterdir():
                if p.suffix.lower() in config.IMAGE_EXTENSIONS:
                    pid = patient_id(p.name, c)
                    por_pasta[s].add(pid)
                    por_classe[c].add(pid)
    for s, ids in por_pasta.items():
        print(s, len(ids))
    print("total", len(set().union(*por_pasta.values())))
    for c, ids in por_classe.items():
        print(c, len(ids))
    for a, b in (("train", "val"), ("train", "test"), ("val", "test")):
        print(a, "e", b, len(por_pasta[a] & por_pasta[b]))