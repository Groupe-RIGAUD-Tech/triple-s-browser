"""Stockage persistant anti-rollback (key_epoch) pour Triple S."""
from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path

CHEMIN_EPOCHS_DEFAUT = Path.home() / ".triple_s_epochs.json"


def _valider_epoch(epoch: object) -> int:
    if not isinstance(epoch, int) or isinstance(epoch, bool) or epoch < 1:
        raise ValueError(f"key_epoch invalide : {epoch!r}")
    return epoch


def charger_epochs(chemin: Path = CHEMIN_EPOCHS_DEFAUT) -> dict[str, int]:
    """Charge la table domaine -> key_epoch max. Echoue en mode ferme si corrompu."""
    if not chemin.exists():
        return {}
    try:
        brut = json.loads(chemin.read_text(encoding="utf-8"))
    except Exception as exc:
        raise ValueError(f"Fichier anti-rollback corrompu : {chemin}") from exc
    if not isinstance(brut, dict):
        raise ValueError("Format anti-rollback invalide (dictionnaire attendu).")
    resultat: dict[str, int] = {}
    for k, v in brut.items():
        if not isinstance(k, str) or not k.strip():
            raise ValueError(f"Cle de domaine invalide dans le cache anti-rollback : {k!r}")
        resultat[k] = _valider_epoch(v)
    return resultat


def sauvegarder_epochs(donnees: dict[str, int], chemin: Path = CHEMIN_EPOCHS_DEFAUT) -> None:
    """Ecriture atomique du fichier d'epoques."""
    chemin.parent.mkdir(parents=True, exist_ok=True)
    contenu = json.dumps(donnees, indent=2, sort_keys=True).encode("utf-8")
    fd, tmp_path = tempfile.mkstemp(prefix=".triple_s_epochs_", dir=str(chemin.parent))
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(contenu)
            f.flush()
            os.fsync(f.fileno())
        if os.name == "posix":
            os.chmod(tmp_path, 0o600)
        os.replace(tmp_path, chemin)
    except Exception:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise


def verifier_et_enregistrer_epoch(
    domaine: str,
    key_epoch: int,
    min_defaut: int = 1,
    chemin: Path = CHEMIN_EPOCHS_DEFAUT,
) -> int:
    """Refuse tout rollback (key_epoch < max connu) et persiste toute nouvelle epoque superieure."""
    epoch_val = _valider_epoch(key_epoch)
    min_val = _valider_epoch(min_defaut)
    table = charger_epochs(chemin)
    seuil = max(min_val, table.get(domaine, min_val))

    if epoch_val < seuil:
        raise ValueError(
            f"Alerte anti-rollback pour {domaine} : key_epoch recu ({epoch_val}) < minimum exige ({seuil})."
        )

    if epoch_val > table.get(domaine, 0):
        table[domaine] = epoch_val
        sauvegarder_epochs(table, chemin)

    return epoch_val
