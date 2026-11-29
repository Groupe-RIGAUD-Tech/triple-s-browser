import hashlib
import json
import jcs

EXPECTED_ALG = "ML-DSA-65"
REGISTRY_DOMAIN = "sss-registry-v2"


def canonicalize_json(data: dict) -> bytes:
    """Transforme un dictionnaire en octets JSON stricts (RFC 8785 JCS)."""
    return jcs.canonicalize(data)


def build_signing_input(domain: str, alg: str, key_epoch: int, payload_bytes: bytes) -> bytes:
    """Construit l'objet exact à signer avec séparation de domaine."""
    envelope_header = {
        "schema_version": "2.2",
        "domain": domain,
        "alg": alg,
        "key_epoch": key_epoch,
        "payload_sha256": hashlib.sha256(payload_bytes).hexdigest(),
    }
    return canonicalize_json(envelope_header)


def create_signed_envelope(registry_data: dict, key_epoch: int, sign_fn) -> dict:
    """
    Génère le contenu complet de registre.json.sig.
    sign_fn : ta fonction ML-DSA-65 qui prend des bytes et renvoie la signature en hex.
    """
    payload_bytes = canonicalize_json(registry_data)
    signing_input = build_signing_input(REGISTRY_DOMAIN, EXPECTED_ALG, key_epoch, payload_bytes)
    signature_hex = sign_fn(signing_input)

    return {
        "schema_version": "2.2",
        "domain": REGISTRY_DOMAIN,
        "alg": EXPECTED_ALG,
        "key_epoch": key_epoch,
        "payload_sha256": hashlib.sha256(payload_bytes).hexdigest(),
        "signature": signature_hex,
    }


def verify_signed_envelope(
    registry_data: dict,
    envelope: dict,
    trusted_keys_by_epoch: dict,
    min_allowed_epoch: int,
    verify_fn,
) -> bool:
    """
    Vérifie l'enveloppe côté navigateur Triple S.
    Bloque automatiquement tout changement d'algorithme ou retour vers une ancienne clé.
    """
    if envelope.get("domain") != REGISTRY_DOMAIN:
        raise ValueError("Séparation de domaine invalide.")

    if envelope.get("alg") != EXPECTED_ALG:
        raise ValueError(f"Algorithme refusé (anti-downgrade) : {envelope.get('alg')}")

    epoch = envelope.get("key_epoch")
    if not isinstance(epoch, int) or epoch < min_allowed_epoch:
        raise ValueError(f"Époque de clé expirée ou refusée : {epoch}")

    public_key = trusted_keys_by_epoch.get(epoch)
    if not public_key:
        raise ValueError(f"Clé publique inconnue pour l'époque {epoch}")

    payload_bytes = canonicalize_json(registry_data)
    expected_hash = hashlib.sha256(payload_bytes).hexdigest()
    if envelope.get("payload_sha256") != expected_hash:
        raise ValueError("Le fichier registre.json a été altéré.")

    signing_input = build_signing_input(REGISTRY_DOMAIN, EXPECTED_ALG, epoch, payload_bytes)
    return verify_fn(public_key, signing_input, envelope["signature"])