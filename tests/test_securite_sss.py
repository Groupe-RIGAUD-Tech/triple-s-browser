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

def test_sss_pack_verify_domaine_et_fichier_intrus(tmp_path: Path):
    import subprocess, sys

    dist = tmp_path / "dist"
    dist.mkdir()
    (dist / "index.html").write_text("<h1>Test Triple S</h1>", encoding="utf-8")

    cle_sk = tmp_path / "client.sk"
    cle_pk = tmp_path / "client.pk.hex"

    # 1. Empaquetage + signature
    r_pack = subprocess.run(
        [sys.executable, "sss_pack.py", "pack", "test.sss", str(dist), "--jours", "30", "--cle", str(cle_sk), "--pk", str(cle_pk)],
        capture_output=True, text=True
    )
    assert r_pack.returncode == 0, r_pack.stdout + r_pack.stderr

    # 2. Verification OK avec le bon domaine
    r_ok = subprocess.run(
        [sys.executable, "sss_pack.py", "verify", str(dist), "--pk", str(cle_pk), "--domaine", "test.sss"],
        capture_output=True, text=True
    )
    assert r_ok.returncode == 0, r_ok.stdout + r_ok.stderr

    # 3. Rejet si le domaine attendu ne correspond pas
    r_bad_dom = subprocess.run(
        [sys.executable, "sss_pack.py", "verify", str(dist), "--pk", str(cle_pk), "--domaine", "autre.sss"],
        capture_output=True, text=True
    )
    assert r_bad_dom.returncode != 0

    # 4. Rejet si un fichier supplementaire non signe est ajoute dans dist/
    (dist / "intrus.html").write_text("<p>non signe</p>", encoding="utf-8")
    r_intrus = subprocess.run(
        [sys.executable, "sss_pack.py", "verify", str(dist), "--pk", str(cle_pk), "--domaine", "test.sss"],
        capture_output=True, text=True
    )
    assert r_intrus.returncode != 0
    assert "supplementaire" in (r_intrus.stdout + r_intrus.stderr).lower()

def test_sss_pack_domaine_obligatoire_et_min_epoch(tmp_path: Path):
    import subprocess, sys

    dist = tmp_path / "dist"
    dist.mkdir()
    (dist / "index.html").write_text("<h1>Test Epoch</h1>", encoding="utf-8")

    cle_sk = tmp_path / "client.sk"
    cle_pk = tmp_path / "client.pk.hex"

    r_pack = subprocess.run(
        [sys.executable, "sss_pack.py", "pack", "test.sss", str(dist), "--jours", "30", "--epoch", "2", "--cle", str(cle_sk), "--pk", str(cle_pk)],
        capture_output=True, text=True
    )
    assert r_pack.returncode == 0, r_pack.stdout + r_pack.stderr

    # 1. Rejet si --domaine est omis
    r_no_dom = subprocess.run(
        [sys.executable, "sss_pack.py", "verify", str(dist), "--pk", str(cle_pk)],
        capture_output=True, text=True
    )
    assert r_no_dom.returncode != 0

    # 2. Rejet si key_epoch (2) < --min-epoch (3) (anti-rollback)
    r_rollback = subprocess.run(
        [sys.executable, "sss_pack.py", "verify", str(dist), "--pk", str(cle_pk), "--domaine", "test.sss", "--min-epoch", "3"],
        capture_output=True, text=True
    )
    assert r_rollback.returncode != 0
    assert "obsolete" in (r_rollback.stdout + r_rollback.stderr).lower()

    # 3. OK si key_epoch (2) >= --min-epoch (2)
    r_ok = subprocess.run(
        [sys.executable, "sss_pack.py", "verify", str(dist), "--pk", str(cle_pk), "--domaine", "test.sss", "--min-epoch", "2"],
        capture_output=True, text=True
    )
    assert r_ok.returncode == 0, r_ok.stdout + r_ok.stderr
