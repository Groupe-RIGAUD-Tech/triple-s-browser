#!/usr/bin/env python3
"""
Générateur de CBOM (Cryptography Bill of Materials) au format OWASP CycloneDX 1.6 (ECMA-424)
pour Triple S (sss://) — Groupe RIGAUD Tech SASU.
"""

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

VERSION_TRIPLE_S = "2.3.0"

def construire_cbom():
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    cbom = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.6",
        "serialNumber": f"urn:uuid:{uuid.uuid4()}",
        "version": 1,
        "metadata": {
            "timestamp": now_iso,
            "tools": {
                "components": [
                    {
                        "type": "application",
                        "name": "generer_cbom.py",
                        "version": "1.0.0",
                        "publisher": "Groupe RIGAUD Tech SASU"
                    }
                ]
            },
            "component": {
                "type": "application",
                "bom-ref": f"triple-s-{VERSION_TRIPLE_S}",
                "name": "Triple S (sss://) Browser & B2B Node",
                "version": VERSION_TRIPLE_S,
                "publisher": "Groupe RIGAUD Tech SASU",
                "description": "Navigateur statique Zero-JS et noeud serveur souverain B2B avec authentification post-quantique hybride."
            }
        },
        "components": [
            {
                "type": "cryptographic-asset",
                "bom-ref": "crypto-mldsa65",
                "name": "ML-DSA-65",
                "description": "Signature post-quantique principale (NIST FIPS 204) utilisee pour l'authentification client, le registre souverain (RFC 8785) et les manifestes de sites (sss-manifest.json).",
                "cryptoProperties": {
                    "assetType": "algorithm",
                    "algorithmProperties": {
                        "primitive": "signature",
                        "parameterSetIdentifier": "65",
                        "executionEnvironment": "software-plain-ram",
                        "implementationPlatform": "x86_64",
                        "cryptoFunctions": ["keygen", "sign", "verify"],
                        "classicalSecurityLevel": 192,
                        "nistQuantumSecurityLevel": 3
                    },
                    "oid": "2.16.840.1.101.3.4.3.18"
                }
            },
            {
                "type": "cryptographic-asset",
                "bom-ref": "crypto-ed25519",
                "name": "Ed25519",
                "description": "Signature classique (RFC 8032) utilisee exclusivement en mode hybride avec ML-DSA-65 pour la defense en profondeur (recommandation ANSSI).",
                "cryptoProperties": {
                    "assetType": "algorithm",
                    "algorithmProperties": {
                        "primitive": "signature",
                        "curve": "edwards25519",
                        "executionEnvironment": "software-plain-ram",
                        "cryptoFunctions": ["keygen", "sign", "verify"],
                        "classicalSecurityLevel": 128,
                        "nistQuantumSecurityLevel": 0
                    },
                    "oid": "1.3.101.112"
                }
            },
            {
                "type": "cryptographic-asset",
                "bom-ref": "crypto-hybrid-sig",
                "name": "Ed25519+ML-DSA-65",
                "description": "Schema d'authentification hybride combinant Ed25519 et ML-DSA-65 sur nonce anti-rejeu.",
                "cryptoProperties": {
                    "assetType": "algorithm",
                    "algorithmProperties": {
                        "primitive": "combiner",
                        "cryptoFunctions": ["sign", "verify"],
                        "classicalSecurityLevel": 128,
                        "nistQuantumSecurityLevel": 3
                    }
                }
            },
            {
                "type": "cryptographic-asset",
                "bom-ref": "crypto-aes256gcm",
                "name": "AES-256-GCM",
                "description": "Chiffrement authentifie du coffre d'identite local (.identite_sss.vault).",
                "cryptoProperties": {
                    "assetType": "algorithm",
                    "algorithmProperties": {
                        "primitive": "ae",
                        "parameterSetIdentifier": "256",
                        "mode": "gcm",
                        "executionEnvironment": "software-plain-ram",
                        "cryptoFunctions": ["encrypt", "decrypt"],
                        "classicalSecurityLevel": 256,
                        "nistQuantumSecurityLevel": 5
                    },
                    "oid": "2.16.840.1.101.3.4.1.46"
                }
            },
            {
                "type": "cryptographic-asset",
                "bom-ref": "crypto-sha256",
                "name": "SHA-256",
                "description": "Hachage cryptographique (FIPS 180-4) pour le controle d'integrite des pages statiques (sss-manifest.json), des binaires de release et le calcul des empreintes d'identite.",
                "cryptoProperties": {
                    "assetType": "algorithm",
                    "algorithmProperties": {
                        "primitive": "hash",
                        "parameterSetIdentifier": "256",
                        "executionEnvironment": "software-plain-ram",
                        "cryptoFunctions": ["digest"],
                        "classicalSecurityLevel": 256,
                        "nistQuantumSecurityLevel": 2
                    },
                    "oid": "2.16.840.1.101.3.4.2.1"
                }
            },
            {
                "type": "cryptographic-asset",
                "bom-ref": "crypto-argon2id",
                "name": "Argon2id",
                "description": "Fonction de derivation de cle resistante aux attaques GPU/ASIC (RFC 9106) pour le deverrouillage par mot de passe du coffre local.",
                "cryptoProperties": {
                    "assetType": "algorithm",
                    "algorithmProperties": {
                        "primitive": "kdf",
                        "executionEnvironment": "software-plain-ram",
                        "cryptoFunctions": ["keyderive"],
                        "classicalSecurityLevel": 256,
                        "nistQuantumSecurityLevel": 1
                    }
                }
            },
            {
                "type": "cryptographic-asset",
                "bom-ref": "crypto-totp-hmac-sha1",
                "name": "HMAC-SHA1 (TOTP RFC 6238)",
                "description": "Second facteur humain temporaire (codes a 6 chiffres valables 30 secondes) utilise en complement de la double signature hybride.",
                "cryptoProperties": {
                    "assetType": "algorithm",
                    "algorithmProperties": {
                        "primitive": "mac",
                        "executionEnvironment": "software-plain-ram",
                        "cryptoFunctions": ["tag", "verify"],
                        "classicalSecurityLevel": 128,
                        "nistQuantumSecurityLevel": 1
                    },
                    "oid": "1.2.840.113549.2.7"
                }
            }
        ],
        "dependencies": [
            {
                "ref": f"triple-s-{VERSION_TRIPLE_S}",
                "dependsOn": [
                    "crypto-hybrid-sig",
                    "crypto-aes256gcm",
                    "crypto-sha256",
                    "crypto-argon2id",
                    "crypto-totp-hmac-sha1"
                ]
            },
            {
                "ref": "crypto-hybrid-sig",
                "dependsOn": ["crypto-mldsa65", "crypto-ed25519"]
            }
        ]
    }
    return cbom

if __name__ == "__main__":
    sortie = Path(__file__).resolve().parent / "cbom.json"
    cbom = construire_cbom()
    sortie.write_text(json.dumps(cbom, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[OK] CBOM CycloneDX 1.6 genere : {sortie} ({len(cbom['components'])} actifs cryptographiques)")