import datetime
import hashlib
import json
import os
import sys
import jcs
from dilithium_py.ml_dsa import ML_DSA_65

MANIFEST_DOMAIN = "sss-manifest-v2"
EXPECTED_ALG = "ML-DSA-65"
KEY_EPOCH = 1
VALIDITE_JOURS = 30

EXTENSIONS_AUTORISEES = {".html", ".css", ".png", ".jpg", ".jpeg", ".svg", ".webp", ".ico"}
FICHIER_CLE_PRIVEE = "cle_client_sss.sk"
FICHIER_CLE_PUBLIQUE = "cle_client_sss.pk.hex"


def charger_ou_generer_cles():
    if not os.path.exists(FICHIER_CLE_PRIVEE):
        pk, sk = ML_DSA_65.keygen()
        with open(FICHIER_CLE_PRIVEE, "wb") as f:
            f.write(sk)
        with open(FICHIER_CLE_PUBLIQUE, "w", encoding="utf-8") as f:
            f.write(pk.hex())
        print("=== CLES CLIENT ML-DSA-65 GENEREES ===")
        print(f"1. Gardez '{FICHIER_CLE_PRIVEE}' en securite (JAMAIS dans dist/ ni sur GitHub).")
        print(f"2. Transmettez le contenu de '{FICHIER_CLE_PUBLIQUE}' a Groupe RIGAUD Tech.")
        print("======================================")
        return sk
    with open(FICHIER_CLE_PRIVEE, "rb") as f:
        return f.read()


def sha256_fichier(chemin: str) -> str:
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(65536), b""):
            h.update(bloc)
    return h.hexdigest()


def pack_dist(domaine: str, dossier_dist: str = "dist"):
    if not os.path.isdir(dossier_dist):
        print(f"Erreur : dossier '{dossier_dist}' introuvable.")
        sys.exit(1)

    sk = charger_ou_generer_cles()
    fichiers_manifeste = {}
    racine_abs = os.path.abspath(dossier_dist)

    for racine, _, fichiers in os.walk(racine_abs):
        for nom in sorted(fichiers):
            if nom in ("sss-manifest.json", "sss-manifest.json.sig"):
                continue

            ext = os.path.splitext(nom)[1].lower()
            if ext not in EXTENSIONS_AUTORISEES:
                print(f"[IGNORE - extension non autorisee] {nom}")
                continue

            chemin_complet = os.path.abspath(os.path.join(racine, nom))
            if not chemin_complet.startswith(racine_abs):
                raise ValueError(f"Traversee de dossier bloquee : {chemin_complet}")

            chemin_relatif = "/" + os.path.relpath(chemin_complet, racine_abs).replace("\\", "/")
            if ".." in chemin_relatif:
                raise ValueError(f"Chemin interdit : {chemin_relatif}")

            fichiers_manifeste[chemin_relatif] = sha256_fichier(chemin_complet)

    if "/index.html" not in fichiers_manifeste:
        print("Attention : aucun 'index.html' trouve a la racine de dist/.")

    maintenant = datetime.datetime.now(datetime.timezone.utc)
    expiration = maintenant + datetime.timedelta(days=VALIDITE_JOURS)

    manifeste = {
        "schema_version": "2.2",
        "domain_sss": domaine.lower().strip(),
        "key_epoch": KEY_EPOCH,
        "issued_at": maintenant.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "expires_at": expiration.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "files": fichiers_manifeste,
    }

    payload_bytes = jcs.canonicalize(manifeste)
    payload_sha256 = hashlib.sha256(payload_bytes).hexdigest()

    header_a_signer = {
        "schema_version": "2.2",
        "domain": MANIFEST_DOMAIN,
        "alg": EXPECTED_ALG,
        "key_epoch": KEY_EPOCH,
        "payload_sha256": payload_sha256,
    }
    signing_input = jcs.canonicalize(header_a_signer)
    signature_hex = ML_DSA_65.sign(sk, signing_input).hex()

    enveloppe = dict(header_a_signer)
    enveloppe["signature"] = signature_hex

    with open(os.path.join(racine_abs, "sss-manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifeste, f, indent=2)

    with open(os.path.join(racine_abs, "sss-manifest.json.sig"), "w", encoding="utf-8") as f:
        json.dump(enveloppe, f, indent=2)

    print(f"OK : {len(fichiers_manifeste)} fichier(s) signe(s) pour sss://{domaine}")
    print(f"Validite jusqu'au : {manifeste['expires_at']}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage : python sss_pack.py <domaine.sss> [dossier_dist]")
        sys.exit(1)
    domaine_arg = sys.argv[1]
    dossier_arg = sys.argv[2] if len(sys.argv) > 2 else "dist"
    pack_dist(domaine_arg, dossier_arg)