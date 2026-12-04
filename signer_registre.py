import base64
import getpass
import json
import os
from pathlib import Path
from dilithium_py.ml_dsa import ML_DSA_65
from sss_coffre import LONGUEUR_PHRASE_MIN, charger_coffre, sauvegarder_coffre
from sss_envelope import create_signed_envelope

FICHIER_CLE_PRIVEE_LEGACY = Path("cle_maitre_registre.sk")
FICHIER_CLE_PRIVEE_VAULT = Path("cle_maitre_registre.sk.vault")
FICHIER_REGISTRE = "registre.json"
FICHIER_SIG = "registre.json.sig"
KEY_EPOCH_ACTUELLE = 1


def _demander_nouvelle_phrase() -> str:
    while True:
        p1 = getpass.getpass(f"Nouvelle phrase secrete ({LONGUEUR_PHRASE_MIN} car. min) : ")
        if len(p1) < LONGUEUR_PHRASE_MIN:
            print(f"Erreur : au moins {LONGUEUR_PHRASE_MIN} caracteres requis.")
            continue
        p2 = getpass.getpass("Confirmez la phrase secrete : ")
        if p1 != p2:
            print("Erreur : les phrases ne correspondent pas.")
            continue
        return p1


def charger_ou_generer_cle_maitre() -> bytes:
    # 1. Cas nominal : coffre chiffre existant
    if FICHIER_CLE_PRIVEE_VAULT.exists():
        phrase = getpass.getpass("Phrase secrete de la cle maitre registre : ")
        donnees = charger_coffre(phrase, FICHIER_CLE_PRIVEE_VAULT)
        return base64.b64decode(donnees["sk_b64"])

    # 2. Migration automatique d'une ancienne cle en clair
    if FICHIER_CLE_PRIVEE_LEGACY.exists():
        print("=== MIGRATION DE LA CLE MAITRE VERS UN COFFRE CHIFFRE ===")
        sk = FICHIER_CLE_PRIVEE_LEGACY.read_bytes()
        phrase = _demander_nouvelle_phrase()
        sauvegarder_coffre(
            {"alg": "ML-DSA-65", "key_epoch": KEY_EPOCH_ACTUELLE, "sk_b64": base64.b64encode(sk).decode("ascii")},
            phrase,
            FICHIER_CLE_PRIVEE_VAULT,
        )
        print(f"Cle migree et chiffree dans '{FICHIER_CLE_PRIVEE_VAULT}'.")
        print(f"IMPORTANT : supprimez maintenant l'ancien fichier en clair '{FICHIER_CLE_PRIVEE_LEGACY}'.")
        return sk

    # 3. Premiere generation
    pk, sk = ML_DSA_65.keygen()
    print("=== NOUVELLE PAIRE ML-DSA-65 GENEREE ===")
    phrase = _demander_nouvelle_phrase()
    sauvegarder_coffre(
        {"alg": "ML-DSA-65", "key_epoch": KEY_EPOCH_ACTUELLE, "sk_b64": base64.b64encode(sk).decode("ascii")},
        phrase,
        FICHIER_CLE_PRIVEE_VAULT,
    )
    print(f"1. Garde '{FICHIER_CLE_PRIVEE_VAULT}' UNIQUEMENT sur ton PC (jamais sur GitHub).")
    print("2. Copie cette cle publique dans navigateur_triple_s.py :\n")
    print(pk.hex())
    print("\n========================================")
    return sk


def signer():
    sk = charger_ou_generer_cle_maitre()
    if not os.path.exists(FICHIER_REGISTRE):
        print(f"Place ton fichier '{FICHIER_REGISTRE}' dans ce dossier puis relance ce script.")
        return

    with open(FICHIER_REGISTRE, "r", encoding="utf-8") as f:
        registry_data = json.load(f)

    envelope = create_signed_envelope(
        registry_data=registry_data,
        key_epoch=KEY_EPOCH_ACTUELLE,
        sign_fn=lambda data_bytes: ML_DSA_65.sign(sk, data_bytes).hex(),
    )

    with open(FICHIER_SIG, "w", encoding="utf-8") as f:
        json.dump(envelope, f, indent=2)

    print(f"Enveloppe signee RFC 8785 + ML-DSA-65 generee : {FICHIER_SIG} (epoch {KEY_EPOCH_ACTUELLE})")


if __name__ == "__main__":
    signer()
