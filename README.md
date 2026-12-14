[![Triple S Security CI](https://github.com/Groupe-RIGAUD-Tech/triple-s-browser/actions/workflows/ci.yml/badge.svg)](https://github.com/Groupe-RIGAUD-Tech/triple-s-browser/actions/workflows/ci.yml)
# 🛡️ Triple S Browser (`sss://`) — Sovereign Static Web & Post-Quantum Identity

[![Version](https://img.shields.io/badge/Version-2.7.0-D4AF37?style=for-the-badge)](https://grouperigaudtech.fr/#triple-s)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20(64--bit)-202124?style=for-the-badge)](https://github.com/Groupe-RIGAUD-Tech/triple-s-browser/releases)
[![Security](https://img.shields.io/badge/Security-Zero--JS%20%7C%20Ed25519%20%2B%20ML--DSA--65-D4AF37?style=for-the-badge)](#)
[![License](https://img.shields.io/badge/License-Source--Available-1e293b?style=for-the-badge)](LICENSE)

[🇫🇷 Version Française](#-version-française) | [🇬🇧 English Version](#-english-version)

---
> **📢 Information / Notice :** Le code source public sur ce dépôt est figé à la **v2.5.0** (archive de transparence). La **dernière version compilée (v2.7.0 — Windows & Linux)**, accompagnée des empreintes **SHA-256**, du **CBOM** et des **SBOM**, est disponible sur 👉 **[grouperigaudtech.fr/#triple-s](https://grouperigaudtech.fr/#triple-s)**.
> **Chercheurs en cryptographie, auditeurs sécurité & organisations critiques :** revue d'architecture sous **accord de confidentialité (NDA)** et démonstration en direct (Nœud Privé autonome, console Zéro-JS, messagerie post-quantique `X25519 + ML-KEM-768` en RAM) sur demande : `contact@grouperigaudtech.fr`.
>
> *Public source code on this repository is frozen at **v2.5.0** (transparency archive). The **latest compiled release (v2.7.0 — Windows & Linux)** with **SHA-256** checksums, **CBOM**, and **SBOM** is available at 👉 **[grouperigaudtech.fr/#triple-s](https://grouperigaudtech.fr/#triple-s)**.*
> ***Cryptography researchers, security auditors & critical organizations:** architecture review under **NDA** and live demonstrations (Autonomous Private Node, Zero-JS admin console, in-memory `X25519 + ML-KEM-768` messaging) available upon request: `contact@grouperigaudtech.fr`.*

<p align="center">
  <img src="docs/images/triple-s-browser-v2.7.png" alt="Triple S Browser v2.7.0 — Interface Zéro-JS & Identité Post-Quantique" width="880">
</p>

## 🇫🇷 Version Française

### Qu'est-ce que le Navigateur Triple S ?
**Triple S** est un navigateur souverain et un protocole réseau natif (`sss://`, port TCP 1965) conçu pour les infrastructures critiques, les entreprises et l'ère post-quantique.

Contrairement aux navigateurs classiques qui exécutent des milliers de lignes de code dynamique à chaque visite, Triple S applique une règle architecturale stricte : **zéro JavaScript, zéro plugin, zéro cookie et zéro exécutable sur les domaines `sss://`**.

### Nouveautés & Caractéristiques Clés (V2.5.0)
- **Téléchargement Burn-After-Read en RAM:** (TTL 10 min, vérification SHA-256, suppression après lecture), les portails vitrines Zéro-JS embarqués (sss://sss.sss), l'amorce du chiffrement de capsule post-quantique et la durée de session admin sans cookie.
- **Bouclier Anti-Agents IA (`Challenge 61` & `--anti-ia`) :** Filtrage natif sur la couche TCP bloquant les robots et agents IA non authentifiés avant toute livraison HTML, par signature hybride **Ed25519 + ML-DSA-65**, nonce unique (32 octets) et session *Zero-Cookie*.
- **Nœud B2B Clé en Main (`noeud_sss.py`) :** Serveur TCP natif port 1965 avec modes `public` et `prive` (liste blanche cryptographique fermée), interface bilingue FR/EN et révocation/autorisation à chaud en CLI (`--lister`, `--autoriser`, `--revoquer`, `--reactiver`).
- **Isolation Multi-Onglets, Annuaire & Chaîne de Confiance :** Isolation réseau stricte par onglet, moteur de recherche de disponibilité `.sss` Zéro-JS (`sss://annuaire.sss`) et détail visuel des **10 055 octets** de preuves cryptographiques dans l'`Espace Client`.
- **Enveloppes Signées RFC 8785 & Manifestes Clients (`sss_pack.py`) :** Canonicalisation stricte **RFC 8785 (JCS)** avec protection anti-rétrogradation (`key_epoch`), signature post-quantique des sites clients (`sss-manifest.json`) et vérification **SHA-256** au bit près avant affichage.
- **Authentification Post-Quantique Native (`sss-auth://`) :** Connexion sans mot de passe par double signature cryptographique **Ed25519 + ML-DSA-65 (standard NIST FIPS 204)**, **2FA TOTP avec enrôlement par QR Code hors-ligne (`segno`)** et nonce anti-rejeu.
- **Registre Souverain Signé (`registre_v2.json.sig`) :** Vérification cryptographique **ML-DSA-65** du registre officiel `.sss` pour empêcher toute altération, avec résolution par identifiant légal (SIRET, TVA UE, UID, D-U-N-S) et annuaire statique `sss://annuaire.sss`.
- **Coffre Chiffré Local (`.identite_sss.vault`) :** Clé maître 256 bits et coordonnées chiffrées localement (**Argon2id + AES-256-GCM**), dérivation de clés unique par domaine et verrouillage automatique en RAM après chaque action.
- **5 Parcours B2B Souverains (Espace Client Démo) :** Inscription cryptographique, Connexion double facteur avec consentement granulaire, Contact entreprise zéro-spam, Validation d'achat signée (simulation `0.00 EUR`) et Test en direct du Bouclier Anti-Agents IA (Étape 5).
- **Transparence & Intégrité :** Installeur Windows dédié (Inno Setup), archive Linux x64, empreintes **SHA-256**, **SBOM CycloneDX** et inventaire cryptographique **CBOM (`cbom.json`)** publiés à chaque version.
- **Architecture *Zero-Knowledge* :** Zéro base de données centrale. Aucune clé privée ni donnée personnelle n'est collectée par l'éditeur.

### Architecture Cryptographique, Spécifications & Modèle de Menaces

#### 1. Pourquoi ML-DSA-65 (et rôle de ML-KEM)
Triple S distingue strictement **authentification/intégrité** et **chiffrement du transport** :
- **ML-DSA-65 (NIST FIPS 204) + Ed25519 :** utilisés dès aujourd'hui pour la **signature** (registre souverain, authentification `sss-auth://` et manifestes de sites). Aucune dépendance à RSA.
- **ML-KEM-768 (NIST FIPS 203) :** algorithme d'**échange de clés** prévu pour le chiffrement natif du transport sur le port 1965 en **v3.0**. En v2.x, les sites en mode `https_statique` s'appuient sur le TLS de l'hébergeur pour le transport, tout en garantissant l'intégrité applicative par signature ML-DSA-65.

#### 2. Composition des clés & Primitives utilisées
- **Clé maître du registre / Manifestes client :** paire asymétrique **ML-DSA-65** (clé publique embarquée/référencée en hexadécimal, clé privée conservée hors-ligne).
- **Identité utilisateur (`sss-auth://`) :** double paire **Ed25519 + ML-DSA-65** dérivée par domaine, protégée localement dans `.identite_sss.vault` par **Argon2id** (dérivation de mot de passe) et **AES-256-GCM** (chiffrement authentifié).
- **Bibliothèques Python principales :** `dilithium-py` (ML-DSA-65), `jcs` (canonicalisation JSON RFC 8785), `segno` (QR Codes 2FA hors-ligne), `PyQt6` / `QtWebEngine` (moteur de rendu avec JavaScript et plugins désactivés).

#### 3. Flux de vérification (`sss://`)
```text
[Navigateur Triple S]
   │
   ├── 1. Télécharge registre.json + registre_v2.json.sig
   │      └── Vérifie l'enveloppe (RFC 8785 + ML-DSA-65 + key_epoch anti-downgrade)
   │
   ├── 2. Résout le domaine .sss (SIRET / ID légal + mode https_statique ou noeud_sss:1965)
   │
   ├── 3. Récupère la page statique (Zéro-JS / Zéro-Cookie)
   │      └── Vérifie sss-manifest.json.sig + SHA-256 du fichier
   │
   └── 4. Si lien sss-auth:// → Déverrouille le coffre local → Signe (Ed25519 + ML-DSA-65) + 2FA TOTP
```
#### 4. Format des enveloppes signées (`registre_v2.json.sig` / `sss-manifest.json.sig`)
Les signatures reposent sur la canonicalisation stricte **RFC 8785 (JCS)** avec séparation de domaine et contrôle d'époque anti-rétrogradation :
```json
{
  "schema_version": "2.2",
  "domain": "sss-registry-v2",
  "alg": "ML-DSA-65",
  "key_epoch": 1,
  "payload_sha256": "<sha256_du_json_canonicalise>",
  "signature": "<signature_ML_DSA_65_hex>"
}
```

#### 5. État réel : Implémenté vs Prévu
| Composant | Statut |
| :--- | :--- |
| Rendu Zéro-JS / Zéro-Cookie & protocole `sss://` (port 1965) | **Implémenté (v2.1)** |
| Coffre local Argon2id + AES-256-GCM & `sss-auth://` (Ed25519 + ML-DSA-65 + TOTP) | **Implémenté (v2.1)** |
| Registre signé ML-DSA-65 + SBOM CycloneDX + SHA-256 | **Implémenté (v2.1)** |
| Enveloppe RFC 8785, `key_epoch` anti-downgrade & outil client `sss_pack.py` | **Implémenté (v2.2)** |
| Nœud B2B `noeud_sss.py` (liste blanche + CLI), isolation multi-onglets & recherche annuaire Zéro-JS | **Implémenté (v2.3)** |
| Bouclier Anti-Agents IA (`Challenge 61`, option `--anti-ia`) & inventaire cryptographique CBOM | **Implémenté (v2.4)** |
| Burn-After-Read en RAM (TTL 10 min, SHA-256, effacement immédiat), portails vitrines `sss://sss.sss`, session admin sans cookie & amorce du chiffrement de capsule post-quantique | **Implémenté (v2.5)** |
| Évolutions majeures (transport post-quantique avancé, intégration matérielle & déploiements dédiés) | **Développement privé (sur contact)** |

#### 6. Modèle de menaces, limites connues & audit
Ce que Triple S réduit drastiquement : attaques XSS/CSRF, pistage tiers, vol de mots de passe, falsification du registre ou altération silencieuse d'un site statique.

Limites actuelles : le transport natif port 1965 n'est pas encore chiffré en ML-KEM-768 (prévu en v3.0) ; la sécurité du coffre local repose sur l'intégrité du système d'exploitation hôte.

Audit externe : aucun audit cryptographique tiers indépendant n'a encore été réalisé. Le code est publié en Source-Available précisément pour permettre la revue publique et préparer un futur audit externe.

### Feuille de Route (Roadmap)

v2.1 : Registre signé ML-DSA-65, QR Code 2FA hors-ligne, installeur Windows dédié et publication du SBOM CycloneDX.

v2.2 : Enveloppes RFC 8785, protection anti-downgrade (key_epoch), outil client sss_pack.py et vérification d'intégrité sss-manifest.json.

v2.3 : Nœud B2B `noeud_sss.py` (mode privé liste blanche & gestion CLI), isolation multi-onglets, recherche de disponibilité Zéro-JS et détail de la chaîne de confiance (10 055 octets).

v2.4 : Bouclier Anti-Agents IA (Challenge 61 TCP + option `--anti-ia`), mise à jour intégrée avec vérification SHA-256 locale, inventaire cryptographique CBOM (`cbom.json`), installeur Windows avec icône officielle et archive Linux x64.

v2.5 (Dernière version publique) : Portails vitrines Zéro-JS (`sss://sss.sss`), téléchargement Burn-After-Read en RAM (TTL 10 min, SHA-256), durée de session administrateur sans cookie, amorce du chiffrement de capsule post-quantique et paquets Linux (`.deb` / `.tar.gz`).

**Suite du développement privé (v2.6.0 – v2.7.0+) :** Les versions récentes intègrent désormais un **Nœud Privé autonome** (console locale Zéro-JS, topologie dynamique, liste blanche `ML-DSA-65`) ainsi qu'une **messagerie post-quantique hybride** (`X25519 + ML-KEM-768` + `AES-256-GCM`) en mémoire RAM (*Burn-After-Read*) déployable sur serveur dédié ou réseau interne isolé. Pour une démonstration en direct, un audit cryptographique sous NDA ou un déploiement B2B, contactez-nous à `contact@grouperigaudtech.fr`.

### Téléchargement & Installation
Téléchargez la **dernière version (v2.7.0)** — installateur Windows 64-bit, archive Linux `x86_64`, empreintes SHA-256, CBOM et SBOM :  
👉 **[Télécharger Triple S v2.7.0 sur grouperigaudtech.fr](https://grouperigaudtech.fr/#triple-s)**  
*(Les archives jusqu'à la v2.5.0 restent consultables dans l'[onglet Releases](https://github.com/Groupe-RIGAUD-Tech/triple-s-browser/releases)).*

### Empreintes SHA-256 (Archive v2.5.0 sur GitHub)
- `installer_triple_s.exe` : `0375BE1CED27042A10836C7BD2901C777849A35CCC368ACEF2384A65895F55C5`
- `TripleS-Browser-v2.5.0-linux-amd64.deb` : `0e7bd4a8755036fd20342ed1a17233a10c600d38f7a5c4797ff9f5703f8cb842`
- `TripleS-Browser-v2.5.0-linux-x64.tar.gz` : `4c8c75f0e59d759fc0309fc26a5ae7b0d784654ee741a6b324049`

*Note Linux (Ubuntu / Wayland) :*
```bash
tar -xzvf TripleS-Browser-v2.5.0-linux-x64.tar.gz
cd TripleS-Browser
QT_QPA_PLATFORM=xcb ./TripleS-Browser

```

### Offre de Lancement Entreprises

Les **1 000 premiers noms de domaine `.sss` sont attribués gratuitement la première année** (1 domaine par entreprise vérifiée).

📩 Contact & pré-réservation : `contact@grouperigaudtech.fr`

### Licence & Propriété Intellectuelle

Ce projet est distribué sous licence **Source-Available** (voir le fichier [`LICENSE`](LICENSE)) et protégé par un **dépôt e-Soleau auprès de l'INPI**. Le code est ouvert à l'audit de sécurité ; toute copie ou exploitation commerciale sans autorisation écrite est interdite.

---

## 🇬🇧 English Version

### What is Triple S Browser?

**Triple S** is a sovereign browser and native network protocol (`sss://`, TCP port 1965) built for critical infrastructures, businesses, and the post-quantum era.

Unlike conventional browsers that execute complex dynamic code on every page load, Triple S enforces a strict architectural rule: **zero JavaScript, zero plugins, zero cookies, and zero executables on `sss://` domains**.

### Core Features (V2.5.0)

- **Showcase Portals (`sss://sss.sss`), RAM Burn-After-Read & Cookieless Admin Session:** Bundled Zero-JS showcase portals, RAM-only Burn-After-Read file downloads (10-min TTL, SHA-256 integrity check, immediate memory wipe), early post-quantum capsule encryption, and administrator-defined cookieless session duration.

- **Anti-AI Agent Shield (`Challenge 61` & `--anti-ia`):** Native TCP-layer filtering blocking unauthenticated bots and AI agents before HTML delivery, enforced by hybrid **Ed25519 + ML-DSA-65** signatures, single-use 32-byte nonces, and zero-cookie sessions.

- **Turnkey B2B Node (`noeud_sss.py`):** Native TCP port 1965 server supporting `public` and `prive` (closed cryptographic whitelist) modes, bilingual FR/EN UI, and hot CLI access control (`--lister`, `--autoriser`, `--revoquer`, `--reactiver`).
- **Multi-Tab Isolation, Directory Search & Chain of Trust UX:** Strict per-tab network isolation, built-in Zero-JS `.sss` availability checker (`sss://annuaire.sss`), and visual breakdown of the **10,055-byte** end-to-end cryptographic proof stack in `Client Portal`.
- **RFC 8785 Signed Envelopes & Client Manifests (sss_pack.py):** Strict RFC 8785 (JCS) canonicalization with anti-downgrade key_epoch enforcement, post-quantum client site signing (sss-manifest.json), and bit-exact SHA-256 verification before rendering.

- **Native Post-Quantum Authentication (sss-auth://):** Passwordless authentication powered by hybrid Ed25519 + ML-DSA-65 (NIST FIPS 204) dual signatures, TOTP 2FA with offline QR code enrollment (segno), and one-time anti-replay nonces.

- **ML-DSA-65 Signed Registry (registre_v2.json.sig):** Post-quantum cryptographic verification of the official .sss registry to prevent tampering, mapping domains to verified corporate legal IDs (SIRET, EU VAT, UID, D-U-N-S) with the built-in sss://annuaire.sss directory.

- **Local Encrypted Vault (.identite_sss.vault):** 256-bit master key and user profile encrypted locally (Argon2id + AES-256-GCM), per-domain key derivation, and automatic RAM locking after every action.

- **5 Sovereign B2B Workflows (Client Portal Demo):** Cryptographic registration, 2FA login with granular consent, zero-spam company contact, signed purchase validation (0.00 EUR simulation), and live Anti-AI Agent Shield test (Step 5).

- **Supply-Chain Transparency:** Dedicated Windows 64-bit Installer (Inno Setup), Linux x64 archive, SHA-256 checksums, CycloneDX SBOM, and Cryptographic Bill of Materials (**CBOM `cbom.json`**) published with every release.

- **Zero-Knowledge Architecture:** Zero central database. Groupe RIGAUD Tech never collects or stores private keys or personal data.

### Cryptographic Architecture, Specifications & Threat Model

#### 1. Why ML-DSA-65 (and the Role of ML-KEM)
Triple S strictly separates authentication/integrity from transport encryption:

ML-DSA-65 (NIST FIPS 204) + Ed25519: used today for digital signatures (sovereign registry, sss-auth:// login, and site manifests). Zero RSA dependency.

ML-KEM-768 (NIST FIPS 203): post-quantum key exchange planned for native TCP port 1965 transport encryption in v3.0. In v2.x, https_statique sites rely on the host's TLS for transport while enforcing application-layer integrity via ML-DSA-65 signatures.

#### 2. Key Composition & Cryptographic Libraries
- **Registry Master Key / Client Manifests:** asymmetric **ML-DSA-65** key pair (public key pinned/referenced in hex, private key kept offline).
- **User Identity (`sss-auth://`):** hybrid **Ed25519 + ML-DSA-65** per-domain derived keys, stored locally in `.identite_sss.vault` encrypted with **Argon2id** and **AES-256-GCM**.
- **Core Python Libraries:** `dilithium-py` (ML-DSA-65), `jcs` (RFC 8785 JSON Canonicalization), `segno` (offline 2FA QR codes), `PyQt6` / `QtWebEngine` (rendering engine with JavaScript and plugins disabled).

#### 3. Verification Flow (`sss://`)

```text
[Triple S Browser]
   │
   ├── 1. Fetches registre.json + registre_v2.json.sig
   │      └── Verifies signed envelope (RFC 8785 + ML-DSA-65 + anti-downgrade key_epoch)
   │
   ├── 2. Resolves .sss domain (Legal ID + https_statique or noeud_sss:1965 mode)
   │
   ├── 3. Loads static page (Zero-JS / Zero-Cookie)
   │      └── Verifies sss-manifest.json.sig + file SHA-256
   │
   └── 4. On sss-auth:// link → Unlocks local vault → Signs (Ed25519 + ML-DSA-65) + TOTP 2FA
```
#### 4. Signed Envelope Format (`registre_v2.json.sig` / `sss-manifest.json.sig`)
Signatures use strict RFC 8785 (JCS) canonicalization with domain separation and anti-downgrade epoch checks:
```json
{
  "schema_version": "2.2",
  "domain": "sss-registry-v2",
  "alg": "ML-DSA-65",
  "key_epoch": 1,
  "payload_sha256": "<sha256_of_canonical_json>",
  "signature": "<ML_DSA_65_signature_hex>"
}
```

#### 5. Implementation Status: Live vs Planned
| Component | Status |
| :--- | :--- |
| Zero-JS / Zero-Cookie rendering & `sss://` protocol (port 1965) | **Implemented (v2.1)** |
| Local Argon2id + AES-256-GCM vault & `sss-auth://` (Ed25519 + ML-DSA-65 + TOTP) | **Implemented (v2.1)** |
| ML-DSA-65 signed registry + CycloneDX SBOM + SHA-256 checksums | **Implemented (v2.1)** |
| RFC 8785 envelope, anti-downgrade `key_epoch` & client `sss_pack.py` tool | **Implemented (v2.2)** |
| Turnkey B2B node (`noeud_sss.py`), multi-tab isolation & Zero-JS directory search | **Implemented (v2.3)** |
| Anti-AI Agent Shield (`Challenge 61`, `--anti-ia` flag) & CBOM inventory | **Implemented (v2.4)** |
| In-memory Burn-After-Read (10-min TTL, SHA-256, immediate wipe), `sss://sss.sss` showcase portals, cookieless admin session & early post-quantum capsule encryption | **Implemented (v2.5)** |
| Next-generation releases (advanced post-quantum transport, hardware integration & dedicated B2B deployments) | **Private development (on request)** |
  
#### 6. Threat Model, Known Limitations & Audit Status
Mitigated threats: XSS/CSRF attacks, third-party tracking, password reuse/theft, registry tampering, and silent defacement of static sites.

Current limitations: native port 1965 transport does not yet include ML-KEM-768 encryption (planned for v3.0); local vault security assumes an uncompromised host OS.

External audit: no independent third-party cryptographic audit has been conducted yet. Source code is published as Source-Available to welcome public review and prepare for a formal external audit.
   
### Roadmap
v2.1: ML-DSA-65 signed registry, offline 2FA QR code enrollment, dedicated Windows installer, and CycloneDX SBOM.

v2.2 : RFC 8785 signed envelopes, anti-downgrade key_epoch checks, standalone sss_pack.py CLI tool, and sss-manifest.json integrity verification.

v2.3: Turnkey B2B node (`noeud_sss.py` private whitelist & hot CLI), multi-tab isolation, Zero-JS directory availability search, and 10,055-byte Chain of Trust UX.

v2.4: Anti-AI Agent Shield (TCP Challenge 61 + `--anti-ia` flag), in-app verified updater with local SHA-256 check, Cryptographic Bill of Materials (`cbom.json`), Windows installer with official icon, and Linux x64 archive.

v2.5 (Latest Public Release): Bundled Zero-JS showcase portals (`sss://sss.sss`), RAM-only Burn-After-Read downloads (10-min TTL, SHA-256), cookieless admin session duration, early post-quantum capsule encryption, and native Linux packages (`.deb` / `.tar.gz`).

**Private Development Continuity (v2.6.0 – v2.7.0+):** Recent private releases include an **Autonomous Private Node** (Zero-JS local admin console, dynamic network topology, `ML-DSA-65` whitelist) and **hybrid post-quantum messaging** (`X25519 + ML-KEM-768` + `AES-256-GCM`) stored strictly in RAM (*Burn-After-Read*) for dedicated VPS or air-gapped LAN deployments. For a live demonstration, cryptographic review under NDA, or B2B deployment, contact us at `contact@grouperigaudtech.fr`.

### Download & Installation
Download the **latest release (v2.7.0)** — Windows 64-bit installer, Linux `x86_64` archive, SHA-256 checksums, CBOM, and SBOM:  
👉 **[Download Triple S v2.7.0 on grouperigaudtech.fr](https://grouperigaudtech.fr/#triple-s)**  
*(Legacy archives up to v2.5.0 remain available in the [Releases tab](https://github.com/Groupe-RIGAUD-Tech/triple-s-browser/releases)).*

### Binary SHA-256 Checksums (v2.5.0 GitHub Archive)
- `installer_triple_s.exe` : `0375BE1CED27042A10836C7BD2901C777849A35CCC368ACEF2384A65895F55C5`
- `TripleS-Browser-v2.5.0-linux-amd64.deb` : `0e7bd4a8755036fd20342ed1a17233a10c600d38f7a5c4797ff9f5703f8cb842`
- `TripleS-Browser-v2.5.0-linux-x64.tar.gz` : `4c8c75f0e59d759fc0309fc26a5ae7b0d784654ee741a6b324049`

*Linux Note (Ubuntu / Wayland):*

```bash
tar -xzvf TripleS-Browser-v2.5.0-linux-x64.tar.gz
cd TripleS-Browser
QT_QPA_PLATFORM=xcb ./TripleS-Browser

```

### Early-Adopter Business Offer

The **first 1,000 `.sss` domain names are granted free of charge for the first year** (limit 1 domain per verified company).

📩 Registration & inquiries: `contact@grouperigaudtech.fr`

### License & Intellectual Property

This project is distributed under a **Source-Available** license (see [`LICENSE`](LICENSE)) and protected by an **INPI e-Soleau filing**. Source code is open for security auditing; commercial use or redistribution without prior written permission is prohibited.

---

**Édité par / Published by:** Groupe RIGAUD Tech SASU — Sophia Antipolis, France

