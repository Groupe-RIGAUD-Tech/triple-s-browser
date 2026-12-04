import json
from pathlib import Path
import pytest

import sss_coffre
import sss_pack


def test_phrase_secrete_trop_courte():
    with pytest.raises(ValueError, match="12 caracteres"):
        sss_coffre._deriver_cle_coffre("tropcourt11", b"0" * 16, sss_coffre.PARAMS_ARGON2_DEFAUT)


def test_kdf_params_memoire_excessive():
    params_abusifs = {"memory_cost": 99999999, "iterations": 3, "lanes": 4, "length": 32}
    with pytest.raises(ValueError, match="memory_cost"):
        sss_coffre._valider_params_argon2(params_abusifs)


def test_kdf_params_iterations_hors_bornes():
    params_abusifs = {"memory_cost": 65536, "iterations": 99, "lanes": 4, "length": 32}
    with pytest.raises(ValueError, match="iterations"):
        sss_coffre._valider_params_argon2(params_abusifs)


def test_coffre_cycle_complet_et_mauvais_mot_de_passe(tmp_path: Path):
    chemin = tmp_path / "test.vault"
    phrase = "PhraseSecreteSolide2026!"
    sss_coffre.sauvegarder_coffre({"cle": "valeur_test"}, phrase, chemin)

    # Dechiffrement valide
    donnees = sss_coffre.charger_coffre(phrase, chemin)
    assert donnees["cle"] == "valeur_test"

    # Mauvais mot de passe
    with pytest.raises(ValueError):
        sss_coffre.charger_coffre("MauvaisePhraseSecrete2026!", chemin)


def test_coffre_altere_rejete(tmp_path: Path):
    chemin = tmp_path / "corrompu.vault"
    phrase = "PhraseSecreteSolide2026!"
    sss_coffre.sauvegarder_coffre({"cle": "valeur"}, phrase, chemin)

    enveloppe = json.loads(chemin.read_text(encoding="utf-8"))
    enveloppe["kdf_params"]["memory_cost"] = 999999999
    chemin.write_text(json.dumps(enveloppe), encoding="utf-8")

    with pytest.raises(ValueError, match="memory_cost"):
        sss_coffre.charger_coffre(phrase, chemin)


def test_svg_bloque_dans_sss_pack():
    assert ".svg" not in sss_pack.EXTENSIONS_AUTORISEES
    assert ".html" in sss_pack.EXTENSIONS_AUTORISEES
