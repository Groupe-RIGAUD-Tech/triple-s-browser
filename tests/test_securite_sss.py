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

def test_anti_rollback_persistance_et_rejet(tmp_path: Path):
    import sss_anti_rollback as ar

    fichier_etat = tmp_path / "epochs.json"

    # 1. Premiere visite en epoque 2 -> acceptee et enregistree
    assert ar.verifier_et_enregistrer_epoch("clinique.sss", 2, chemin=fichier_etat) == 2
    assert ar.charger_epochs(fichier_etat)["clinique.sss"] == 2

    # 2. Meme epoque 2 -> acceptee
    assert ar.verifier_et_enregistrer_epoch("clinique.sss", 2, chemin=fichier_etat) == 2

    # 3. Retour arriere vers epoque 1 -> rejete (anti-rollback)
    with pytest.raises(ValueError, match="anti-rollback"):
        ar.verifier_et_enregistrer_epoch("clinique.sss", 1, chemin=fichier_etat)

    # 4. Montee en epoque 3 -> acceptee et persistee
    assert ar.verifier_et_enregistrer_epoch("clinique.sss", 3, chemin=fichier_etat) == 3
    with pytest.raises(ValueError, match="anti-rollback"):
        ar.verifier_et_enregistrer_epoch("clinique.sss", 2, chemin=fichier_etat)


def test_anti_rollback_fichier_corrompu_refuse(tmp_path: Path):
    import sss_anti_rollback as ar

    fichier_etat = tmp_path / "epochs.json"
    fichier_etat.write_text("{json_casse", encoding="utf-8")

    with pytest.raises(ValueError, match="corrompu"):
        ar.verifier_et_enregistrer_epoch("clinique.sss", 1, chemin=fichier_etat)

def test_signer_registre_validation_coffre():
    import base64
    from dilithium_py.ml_dsa import ML_DSA_65
    import signer_registre as sr

    _, sk = ML_DSA_65.keygen()
    valide = {"alg": "ML-DSA-65", "key_epoch": sr.KEY_EPOCH_ACTUELLE, "sk_b64": base64.b64encode(sk).decode("ascii")}
    assert sr.valider_coffre_registre(valide) == sk

    with pytest.raises(ValueError, match="Algorithme"):
        sr.valider_coffre_registre({**valide, "alg": "Ed25519"})

    with pytest.raises(ValueError, match="key_epoch"):
        sr.valider_coffre_registre({**valide, "key_epoch": sr.KEY_EPOCH_ACTUELLE + 1})

    with pytest.raises(ValueError, match="Taille"):
        sr.valider_coffre_registre({**valide, "sk_b64": base64.b64encode(b"trop_court").decode("ascii")})


def test_envelope_registre_signature_et_rollback():
    from dilithium_py.ml_dsa import ML_DSA_65
    import sss_envelope as env

    pk, sk = ML_DSA_65.keygen()
    registre = {"clinique.sss": {"url": "http://127.0.0.1:8080", "pk": pk.hex()}}

    enveloppe = env.create_signed_envelope(
        registre,
        key_epoch=2,
        sign_fn=lambda data: ML_DSA_65.sign(sk, data).hex(),
    )
    verify_fn = lambda pub, data, sig_hex: ML_DSA_65.verify(pub, data, bytes.fromhex(sig_hex))

    assert env.verify_signed_envelope(registre, enveloppe, {2: pk}, min_allowed_epoch=2, verify_fn=verify_fn) is True
    with pytest.raises(ValueError, match="refus"):
        env.verify_signed_envelope(registre, enveloppe, {2: pk}, min_allowed_epoch=3, verify_fn=verify_fn)

    registre_altere = {"clinique.sss": {"url": "http://attaquant.local", "pk": pk.hex()}}
    try:
        res_altere = env.verify_signed_envelope(registre_altere, enveloppe, {2: pk}, min_allowed_epoch=2, verify_fn=verify_fn)
        assert res_altere is False
    except ValueError:
        pass


def test_totp_valide_invalide_et_hors_fenetre():
    import sss_auth as auth

    secret = auth.generer_secret_totp()
    ts = 1_700_000_000
    code = auth.calculer_code_totp(secret, timestamp=ts)

    assert auth.verifier_code_totp(secret, code, timestamp=ts) is True
    assert auth.verifier_code_totp(secret, "000000" if code != "000000" else "999999", timestamp=ts) is False
    assert auth.verifier_code_totp(secret, code, timestamp=ts + 120) is False

def test_nonces_consommation_unique_et_anti_rejeu(tmp_path: Path):
    from sss_nonces import GestionnaireNonces

    db_path = tmp_path / "nonces.db"
    ts = 1_700_000_000

    with GestionnaireNonces(db_path) as store:
        nonce, expires = store.emettre(duree_secondes=60, maintenant=ts)
        assert len(nonce) == 32
        assert expires == ts + 60

        # 1. Premiere consommation -> OK
        assert store.consommer(nonce, maintenant=ts + 10) is True
        # 2. Rejeu immediat -> bloque
        assert store.consommer(nonce, maintenant=ts + 11) is False
        # 3. Nonce inconnu -> bloque
        assert store.consommer(b"\x01" * 32, maintenant=ts + 11) is False


def test_nonces_rejet_apres_expiration(tmp_path: Path):
    from sss_nonces import GestionnaireNonces

    db_path = tmp_path / "nonces_exp.db"
    ts = 1_700_000_000

    with GestionnaireNonces(db_path) as store:
        nonce, _ = store.emettre(duree_secondes=30, maintenant=ts)
        assert store.consommer(nonce, maintenant=ts + 31) is False


def test_auth_hybride_ed25519_mldsa65_et_anti_rejeu(tmp_path: Path):
    import os
    import sss_auth as auth
    from sss_nonces import GestionnaireNonces

    master = os.urandom(32)
    origin = "sss://clinique.sss"
    pubs = auth.cles_publiques_site(master, origin)
    ts = 1_700_000_000

    with GestionnaireNonces(tmp_path / "auth_nonces.db") as store:
        nonce, expires = store.emettre(duree_secondes=60, maintenant=ts)
        msg = auth.construire_message(origin, "login", nonce, expires)
        sigs = auth.signer_defi(master, origin, msg)

        # 1. Signature hybride valide + consommation du nonce -> OK
        assert auth.verifier_signature(pubs, sigs, msg, expires=expires, maintenant=ts + 5) is True
        assert store.consommer(nonce, maintenant=ts + 5) is True

        # 2. Rejeu de la meme requete valide -> refuse par le gestionnaire de nonces
        assert store.consommer(nonce, maintenant=ts + 6) is False

        # 3. Alteration d'une seule des deux signatures -> refuse
        sig_ed_cassee = (bytes([sigs[0][0] ^ 0xFF]) + sigs[0][1:], sigs[1])
        assert auth.verifier_signature(pubs, sig_ed_cassee, msg, expires=expires, maintenant=ts + 5) is False

        # 4. Defi expire -> refuse
        assert auth.verifier_signature(pubs, sigs, msg, expires=expires, maintenant=expires + 1) is False

def test_nonces_concurrence_multithread(tmp_path: Path):
    from concurrent.futures import ThreadPoolExecutor
    from sss_nonces import GestionnaireNonces

    ts = 1_700_000_000
    with GestionnaireNonces(tmp_path / "nonces_threads.db") as store:
        nonce, _ = store.emettre(duree_secondes=60, maintenant=ts)

        def tenter(_):
            return store.consommer(nonce, maintenant=ts + 1)

        with ThreadPoolExecutor(max_workers=10) as pool:
            resultats = list(pool.map(tenter, range(10)))

        # Un seul thread sur 10 doit reussir a consommer le nonce
        assert resultats.count(True) == 1
        assert resultats.count(False) == 9
