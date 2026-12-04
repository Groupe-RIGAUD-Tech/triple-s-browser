# 🧭 Vision, Technical Challenges & Roadmap — Triple S (`sss://`)

## Why Triple S Exists
The modern web has drifted away from its original purpose: sharing information safely. Today, loading a simple corporate page triggers dozens of third-party JavaScript trackers, heavy frameworks, and automated scraping by autonomous AI agents.

**Triple S** is an engineering project and sovereign B2B network protocol (`sss://`, TCP port 1965) exploring a radical alternative: **stripping the web back to pure static content, strict protocol-level isolation, and native post-quantum cryptographic identity.**

---

## Current Status (v2.5.0 — Public Release)
Triple S is an operational, cross-platform B2B browser and protocol for **Windows (64-bit)** and **Linux (x64)**.

**What works today:**

- **Quantum-Safe Capsule Encryption, Burn-After-Read RAM Download & Showcase Portal (sss://sss.sss): Early post-quantum capsule encryption is already underway alongside RAM-only Burn-After-Read file downloads (10-minute TTL, SHA-256 integrity check, and immediate memory wipe after read) and embedded Zero-JS showcase portals (sss://sss.sss).
- **Anti-AI Agent Shield (`Challenge 61` & `--anti-ia`):** Native TCP-layer filtering blocking unauthenticated bots and AI agents before HTML delivery, enforced by hybrid **Ed25519 + ML-DSA-65** per-request signatures, single-use 32-byte nonces, and zero-cookie sessions.
- **Turnkey Deployment Packs (CLI & Server):** Headless ZIP kits (`TripleS-Pack1-Site-Statique.zip` & `TripleS-Pack2-Noeud-Prive.zip`) with Windows/Linux launch scripts and deployment guides.
- Turnkey B2B server node (`noeud_sss.py`, TCP port 1965) with `public` and `prive` (closed cryptographic whitelist) modes, bilingual FR/EN UI, hot CLI access control (`--lister`, `--autoriser`, `--revoquer`, `--reactiver`), and static Crisis Cell / PCA portal template.
- Strict multi-tab network isolation, Zero-JS domain availability checker (`sss://annuaire.sss`), reserved domain pages, and a visual breakdown of the **10,055-byte** end-to-end cryptographic proof stack in the Client Portal.
- PyQt6-based browser engine blocking JavaScript, plugins, and cookies on `sss://` domains.
- Native post-quantum passwordless authentication (`sss-auth://`) using hybrid **Ed25519 + ML-DSA-65 (NIST FIPS 204)** dual signatures, **TOTP 2FA with offline QR code enrollment (`segno`)**, and one-time anti-replay nonces.
- Local encrypted vault (`.identite_sss.vault`, **Argon2id + AES-256-GCM**, 12-char min. passphrase) with per-domain key derivation and automatic RAM locking after every action.
- 5 sovereign B2B workflows in the built-in Client Portal Demo: Cryptographic Registration, 2FA Login with granular consent, Zero-Spam Company Contact, Signed Purchase Validation (`0.00 EUR` simulation), and live Anti-AI Agent Shield test (Step 5).
- Sovereign remote registry (`registre.json` + **RFC 8785 / ML-DSA-65 signed envelope `registre_v2.json.sig`** with anti-downgrade `key_epoch`) mapping `.sss` domains to verified corporate legal IDs (SIRET, EU VAT, Swiss UID, D-U-N-S) with permanent B2B Trust Banner and Zero-JS Directory (`sss://annuaire.sss`).
- Client-side post-quantum site integrity via standalone **`sss_pack.py`** CLI tool (`sss-manifest.json` + ML-DSA-65 signature) and bit-exact **SHA-256** verification in the browser before rendering.
- Hybrid `https_statique` hosting mode with automatic `<base href>` injection and built-in Zero-JS `.sss` domain reservation template.
- Unified bilingual UI (**FR / EN**) with OS locale detection and single-button toolbar switcher (`🌐 FR / EN`).
- Verifiable pre-built **Windows 64-bit Installer (Inno Setup)** and **Linux x64 archive (`TripleS-Browser-v2.5.0-linux-x64.tar.gz`)**, published with **SHA-256 checksums**, **CycloneDX SBOM**, and a machine-readable **CBOM (`cbom.json`)**.

**Known limitations (honest list):**
- Windows installer is not yet EV code-signed (triggers Windows SmartScreen).
- Linux users on Ubuntu/Wayland may need to launch with `QT_QPA_PLATFORM=xcb`.
- Software-stored local vault (hardware FIDO2/CTAP2 post-quantum USB key support is planned for v3.0).
- No native video streaming support yet.
- macOS builds and native Linux packages (`.AppImage`) are not packaged yet.

---

## Milestones & Delivery History (v1.0.0 → v4.0.0)

### ✅ v1.0.0 — Core Engine & Static Shield (Shipped)
- [x] **Zero-JS / Zero-Cookie Browser Engine:** Cross-platform PyQt6 desktop client with native script, plugin, and cookie blocking on `sss://`.
- [x] **Local Static Server (`port 1965`):** Built-in `moteur_sss.py` with Path Traversal protection.
- [x] **264-bit Local Cryptographic Identity:** Offline CSPRNG key generation with zero central storage.

### ✅ v1.1.0 — Sovereign B2B Network & Registry (Shipped)
- [x] **Sovereign Remote Registry (`registre.json`):** Maps `.sss` domains to verified corporate legal IDs.
- [x] **Hybrid `https_statique` Hosting:** Zero-port-forwarding static site routing from a company's existing `/sss/` HTTPS folder.
- [x] **Dynamic Zero-JS Directory (`sss://annuaire.sss`):** Live directory generated directly from the registry.
- [x] **Multi-Platform Distribution:** Standalone Windows 64-bit and Linux x64 binaries with SHA-256 verification.

### ✅ v1.2.0 — B2B UX, Trust Layer & Bilingual UI (Shipped)
- [x] **External Images & CSS Support:** Automatic `<base href>` injection in `https_statique` mode.
- [x] **Verified Corporate Identity Badge:** Gold trust banner for verified `.sss` domains, amber for unregistered, grey for standard `https://`.
- [x] **Live Registry Hot-Reload (`🔄`):** Instant `registre.json` synchronization from the toolbar.

### ✅ v2.0.0 — Post-Quantum Auth & Local Vault (Shipped)
- [x] **Hybrid Post-Quantum Authentication (`sss-auth://`):** Ed25519 + ML-DSA-65 dual signatures with anti-replay nonces and TOTP 2FA.
- [x] **Encrypted Local Vault:** Argon2id + AES-256-GCM storage with per-domain key derivation and automatic RAM locking.
- [x] **B2B Client Portal Demo:** 4 interactive sovereign workflows (Registration, 2FA Login, Zero-Spam Contact, Signed Purchase).

### ✅ v2.1.0 — Signed Registry, Offline 2FA QR Code & SBOM (Shipped)
- [x] **ML-DSA-65 Signed Registry (`registre.json.sig`):** Post-quantum signature verification of the `.sss` registry to prevent tampering.
- [x] **Offline 2FA QR Code Enrollment:** Native QR code generation (`segno`) inside the browser for instant authenticator app pairing.
- [x] **SBOM Transparency:** CycloneDX Software Bill of Materials (`sbom-v2.1.0.json`) published alongside SHA-256 checksums.
- [x] **Windows Installer:** Dedicated Inno Setup installer (`installer_triple_s.exe`) with branded icon.

### ✅ v2.2.0 — Hardened Signing & Client Site Manifests (Shipped)
- [x] **Canonicalized Envelopes (RFC 8785 JCS) & Key Epochs:** Enforced strict JSON Canonicalization (JCS), explicit domain separation, algorithm identifiers (`alg`), and `key_epoch` metadata in `registre_v2.json.sig` to enable safe key rotation and prevent downgrade attacks.
- [x] **Signed Client Site Manifests (`sss_pack.py` & `sss-manifest.json`):** Standalone CLI tool allowing businesses to sign their static `dist/` folders with ML-DSA-65 (30-day validity), paired with bit-exact SHA-256 verification in the browser before rendering.

### ✅ v2.3.0 — Turnkey B2B Node, Crisis Portal & Sovereign Directory (Shipped)
- [x] **Turnkey B2B Node (`noeud_sss.py`):** Native TCP port-1965 server supporting `public` and `prive` (closed cryptographic whitelist) modes, bilingual FR/EN UI, and hot CLI access management (`--lister`, `--autoriser`, `--revoquer`, `--reactiver`).
- [x] **Client Static Signing Kit (`Kit_Client_TripleS_v2.3`):** Ready-to-deploy package combining `sss_pack.py`, canonical envelopes (`sss_envelope.py`), a static Crisis Cell / PCA HTML template, and a bilingual deployment guide.
- [x] **Multi-Tab Network Isolation:** Strict per-tab origin and TCP target isolation for concurrent `.sss` sessions.
- [x] **Sovereign Directory Search & Chain of Trust UX:** Built-in Zero-JS domain availability checker (`sss://annuaire.sss`), reserved domain status pages, and visual breakdown of the 10,055-byte end-to-end cryptographic proof stack.

### ✅ v2.4.0 — Anti-AI Agent Shield, CBOM & Verified Updater (Shipped)
- [x] **Anti-AI Agent Shield (`Challenge 61` & `--anti-ia`):** Native TCP-layer strict mode on `noeud_sss` (port 1965) requiring per-request hybrid **Ed25519 + ML-DSA-65** signatures (unlocked once per session) to block autonomous scrapers before HTML delivery, paired with mandatory 2FA human approval for state-changing B2B actions and live Step 5 demo in the Client Portal.
- [x] **Turnkey Deployment Packs (CLI & Server):** Published headless ZIP kits (`TripleS-Pack1-Site-Statique.zip` and `TripleS-Pack2-Noeud-Prive.zip`) with Windows/Linux launch scripts and deployment guides.
- [x] **Cryptographic Inventory (CBOM):** Published a machine-readable Cryptography Bill of Materials (`cbom.json` via `generer_cbom.py`) alongside the SBOM to support NIS 2 / ANSSI / BSI cryptographic inventory requirements.
- [x] **In-App Verified Updater:** One-click update download from the version alert dialog with automatic local SHA-256 integrity verification.
- [x] **Flexible Manifest Validity:** Selectable 30 / 60 / 90-day manifest validity via `--jours` (or interactive prompt, default 90 days) in `sss_pack.py`.
- [x] **2FA UX, Branding & Wayland Polish:** Highlighted 2FA input field in the consent dialog, official branded icon in the Windows installer, Linux x64 `.tar.gz` distribution, and smoother Wayland fallback on Linux.

### ✅ v2.5.0 — Native Packaging, Showcase & Burn-After-Read (Shipped)
- [x] **Built-in Showcase Portal (`sss://sss.sss`):** Bundled Zero-JS overview, Crisis Cell / PCA, and School/Exam demonstration pages inside the compiled binaries.
- [x] **Native Packaging:** `.AppImage` / `.deb` packages for Linux and optional EV code-signing for Windows.
- [x] **Optional Admin-Defined Session Duration:** Cookie-less cryptographic session window (e.g. 15 min) configurable by node administrators in private mode to avoid repeated 2FA prompts across tabs while preserving per-request `Ed25519 + ML-DSA-65` signatures.
- [x] **Burn-After-Read RAM File Download:**

### 🛡️ v3.0.0 — Post-Quantum Transport, Hardware & Witnessed Registry
- [x] **Post-Quantum Transport Layer (Anti-HNDL):** Integrate **ML-KEM-768** key encapsulation directly into the `sss://` transport layer (port 1965) to protect recorded traffic against *Harvest Now, Decrypt Later* attacks, with zero RSA dependency.
- [ ] **Post-Quantum FIDO2 / CTAP2 USB Key Integration:** Hardware-backed **ML-DSA-65** signatures and **ML-KEM-768** key encapsulation on open-source USB microcontrollers.
- [ ] **Witnessed Append-Only Registry & Merkle Batching:** Replace monolithic anchoring with an append-only witnessed log (independent checkpoint observers) and Merkle-tree batching to optimize **ML-DSA-65** (3,309-byte) signature storage across replicated nodes.
- [ ] **Real-World Hardware Benchmarking:** Publish reproducible signing/encapsulation CPU cycle and latency benchmarks for `noeud_sss` servers and USB microcontrollers.
- [ ] **Multi-Family Crypto-Agility:** Leverage existing `alg` and `key_epoch` envelope fields to support a non-lattice fallback signature scheme (e.g. hash-based SLH-DSA / NIST FIPS 205) alongside ML-DSA-65.
- [ ] **Ephemeral Sovereign File Transfer (Burn-After-Read):** Zero-knowledge, end-to-end encrypted peer-to-peer document exchange over `noeud_sss` (port 1965 + ML-KEM-768) encrypting both file content and metadata (filenames and extensions hidden behind opaque IDs), with configurable TTL (e.g. 10 min), recipient public-key restriction, and automatic deletion after verified SHA-256 download.

### 🛡️ v4.0.0
- [ ] **High-Security / CNSA 2.0 Profile:** Optional support for SHA-384, ML-DSA-87, and ML-KEM-1024 via crypto-agility for Defense and Critical Infrastructure (OIV) deployments.

---

## Core Engineering Challenges (Where We Need Help)
Contributions, security audits, and architectural critiques are welcome on the following topics:

1. **Safe Media, Strict Image Filtering & Video Without JavaScript:**
   Image parsers can be exploited even without JavaScript (e.g., `libwebp` / CVE-2023-4863). Goal: enforce a strict whitelist of allowed image formats on `sss://`, isolate media decoding, and explore sandboxed static HTML5 `<video>` streams without tracking vectors.
2. **Post-Quantum Hardware Convergence (v3.0):** Offload **ML-DSA-65** signing and **ML-KEM-768** encapsulation to dedicated hardware USB keys.
3. **Decentralized Static Replication:** Design a lightweight, signed static-file replication layer where nodes only cache verified HTML/CSS—eliminating malware execution risks.
4. **Cross-Platform Packaging:** Clean native packages for Linux (`.AppImage` / `.deb`) and macOS, plus reproducible CI builds.

---

## Security Audits & Feedback
- **Open an Issue:** Found a security flaw, a bug, or a weakness in our threat model? Report it directly in the *Issues* tab.
- **License:** Source-Available (see [`LICENSE`](LICENSE)) — open for transparency and security auditing; commercial use or redistribution requires written permission.

*Project initiated by Cyril Rigaud from Groupe RIGAUD Tech SASU (Sophia Antipolis, France).*
