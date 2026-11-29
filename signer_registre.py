import json
import os
from dilithium_py.ml_dsa import ML_DSA_65
from sss_envelope import create_signed_envelope

FICHIER_CLE_PRIVEE = "cle_maitre_registre.sk"
FICHIER_REGISTRE = "registre.json"
FICHIER_SIG = "registre.json.sig"
KEY_EPOCH_ACTUELLE = 1


def generer_cles_si_absentes():
    if not os.path.exists(FICHIER_CLE_PRIVEE):
        pk, sk = ML_DSA_65.keygen()
        with open(FICHIER_CLE_PRIVEE, "wb") as f:
            f.write(sk)
        print("=== NOUVELLE PAIRE ML-DSA-65 GENEREE ===")
        print("1. Garde 'cle_maitre_registre.sk' UNIQUEMENT sur ton PC (jamais sur GitHub).")
        print("2. Copie cette cle publique dans navigateur_triple_s.py :\n")
        print(pk.hex())
        print("\n========================================")
        return sk
    with open(FICHIER_CLE_PRIVEE, "rb") as f:
        return f.read()


def signer():
    sk = generer_cles_si_absentes()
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