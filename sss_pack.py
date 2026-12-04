import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import stat
import sys
import jcs
from dilithium_py.ml_dsa import ML_DSA_65

MANIFEST_DOMAIN = "sss-manifest-v2"
EXPECTED_ALG = "ML-DSA-65"
DEFAULT_KEY_EPOCH = 1
DUREES_AUTORISEES = (30, 60, 90)
DEFAULT_VALIDITE_JOURS = 90

EXTENSIONS_AUTORISEES = {".html", ".css", ".png", ".jpg", ".jpeg", ".webp", ".ico"}
FICHIER_CLE_PRIVEE = "cle_client_sss.sk"
FICHIER_CLE_PUBLIQUE = "cle_client_sss.pk.hex"
REGEX_DOMAINE_SSS = re.compile(r"^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)*\.sss$")


def securiser_permissions_privees(chemin: str):
    """Restreint l'accès au fichier de clé privée (lecture/écriture propriétaire uniquement sous POSIX)."""
    if os.name == "posix":
        os.chmod(chemin, stat.S_IRUSR | stat.S_IWUSR)


def valider_domaine_sss(domaine_brut: str) -> str:
    domaine = domaine_brut.lower().strip()
    if domaine.startswith("sss://"):
        domaine = domaine[6:]
    domaine = domaine.rstrip("/")

    if not REGEX_DOMAINE_SSS.match(domaine):
        print(f"Erreur : nom de domaine invalide '{domaine_brut}'. Format attendu : exemple.sss")
        sys.exit(1)
    return domaine


def _ecrire_fichier_prive(chemin: str, contenu: bytes) -> None:
    """Cree le fichier exclusivement (O_EXCL/O_NOFOLLOW) avec permissions restrictives (0600 sous POSIX)."""
    if os.path.islink(chemin):
        raise ValueError(f"Refus d'ecrire une cle privee sur un lien symbolique : {chemin}")
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    if hasattr(os, "O_BINARY"):
        flags |= os.O_BINARY
    fd = os.open(chemin, flags, 0o600)
    try:
        f = os.fdopen(fd, "wb")
    except Exception:
        os.close(fd)
        raise
    with f:
        f.write(contenu)
    securiser_permissions_privees(chemin)


def charger_ou_generer_cles(chemin_sk: str = FICHIER_CLE_PRIVEE, chemin_pk: str = FICHIER_CLE_PUBLIQUE) -> bytes:
    if not os.path.exists(chemin_sk):
        pk, sk = ML_DSA_65.keygen()
        _ecrire_fichier_prive(chemin_sk, sk)

        with open(chemin_pk, "w", encoding="utf-8") as f:
            f.write(pk.hex())

        print("=== CLES CLIENT ML-DSA-65 GENEREES ===")
        print(f"1. Gardez '{chemin_sk}' en securite (JAMAIS dans dist/ ni sur GitHub).")
        print(f"2. Copiez le contenu de '{chemin_pk}' dans le formulaire d'inscription Triple S.")
        print("======================================")
        return sk

    with open(chemin_sk, "rb") as f:
        return f.read()


def sha256_fichier(chemin: str) -> str:
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(65536), b""):
            h.update(bloc)
    return h.hexdigest()


def cmd_init(args):
    if os.path.exists(args.cle) and not args.force:
        print(f"Une cle privee existe deja : '{args.cle}'.")
        if os.path.exists(args.pk):
            with open(args.pk, "r", encoding="utf-8") as f:
                print(f"Cle publique ({args.pk}) :\n{f.read().strip()}")
        print("Utilisez --force uniquement si vous souhaitez regenerer une nouvelle paire de cles.")
        return

    if args.force and os.path.exists(args.cle):
        horodatage = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        chemin_bak = f"{args.cle}.{horodatage}.bak"
        with open(args.cle, "rb") as f_old:
            _ecrire_fichier_prive(chemin_bak, f_old.read())
        print(f"Sauvegarde de l'ancienne cle privee creee : '{chemin_bak}'.")
        os.remove(args.cle)

    charger_ou_generer_cles(args.cle, args.pk)


def cmd_pack(args):
    domaine = valider_domaine_sss(args.domaine)
    dossier_dist = args.dossier

    if not os.path.isdir(dossier_dist):
        print(f"Erreur : dossier '{dossier_dist}' introuvable.")
        sys.exit(1)

    if args.jours is None:
        if sys.stdin.isatty():
            print("Duree de validite du certificat/manifeste :")
            print("  1. 30 jours")
            print("  2. 60 jours")
            print("  3. 90 jours (defaut)")
            choix = input("Votre choix [1/2/3] : ").strip()
            correspondance = {"1": 30, "2": 60, "3": 90, "": DEFAULT_VALIDITE_JOURS}
            if choix not in correspondance:
                print("Erreur : choix invalide (attendu : 1, 2 ou 3).")
                sys.exit(1)
            args.jours = correspondance[choix]
        else:
            args.jours = DEFAULT_VALIDITE_JOURS

    if args.jours not in DUREES_AUTORISEES:
        print(f"Erreur : --jours doit etre parmi {DUREES_AUTORISEES}.")
        sys.exit(1)

    if args.epoch < 1:
        print("Erreur : --epoch doit etre >= 1.")
        sys.exit(1)

    sk = charger_ou_generer_cles(args.cle, args.pk)
    fichiers_manifeste = {}
    racine_abs = os.path.abspath(dossier_dist)
    nom_cle_privee = os.path.basename(args.cle)

    for racine, dossiers, fichiers in os.walk(racine_abs):
        # Blocage des liens symboliques sur les dossiers
        for d in dossiers:
            if os.path.islink(os.path.join(racine, d)):
                print(f"Erreur de securite : lien symbolique interdit ({d}).")
                sys.exit(1)

        for nom in sorted(fichiers):
            chemin_complet = os.path.abspath(os.path.join(racine, nom))

            # Garde-fou critique : interdiction absolue d'empaqueter une cle privee
            if nom.endswith(".sk") or nom == nom_cle_privee:
                print(f"ERREUR CRITIQUE : cle privee detectee dans le dossier public ({chemin_complet}).")
                print("Deplacez la cle privee hors de dist/ avant de continuer.")
                sys.exit(1)

            if os.path.islink(chemin_complet):
                print(f"Erreur de securite : lien symbolique interdit ({nom}).")
                sys.exit(1)

            if nom in ("sss-manifest.json", "sss-manifest.json.sig"):
                continue

            ext = os.path.splitext(nom)[1].lower()
            if ext not in EXTENSIONS_AUTORISEES:
                print(f"[IGNORE - extension non autorisee] {nom}")
                continue

            if not chemin_complet.startswith(racine_abs + os.sep):
                raise ValueError(f"Traversee de dossier bloquee : {chemin_complet}")

            chemin_relatif = "/" + os.path.relpath(chemin_complet, racine_abs).replace("\\", "/")
            if ".." in chemin_relatif:
                raise ValueError(f"Chemin interdit : {chemin_relatif}")

            fichiers_manifeste[chemin_relatif] = sha256_fichier(chemin_complet)

    if not fichiers_manifeste:
        print(f"Erreur : aucun fichier statique valide trouve dans '{dossier_dist}'.")
        sys.exit(1)

    if "/index.html" not in fichiers_manifeste:
        print("Attention : aucun 'index.html' trouve a la racine du dossier.")

    maintenant = datetime.datetime.now(datetime.timezone.utc)
    expiration = maintenant + datetime.timedelta(days=args.jours)

    manifeste = {
        "schema_version": "2.2",
        "domain_sss": domaine,
        "key_epoch": args.epoch,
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
        "key_epoch": args.epoch,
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
    print(f"Epoch cle : {args.epoch} | Validite jusqu'au : {manifeste['expires_at']}")


def cmd_verify(args):
    dossier_dist = args.dossier
    racine_abs = os.path.abspath(dossier_dist)
    chemin_manifeste = os.path.join(racine_abs, "sss-manifest.json")
    chemin_sig = os.path.join(racine_abs, "sss-manifest.json.sig")

    for chemin in (chemin_manifeste, chemin_sig, args.pk):
        if not os.path.isfile(chemin):
            print(f"ECHEC : fichier introuvable -> '{chemin}'")
            sys.exit(1)

    with open(chemin_manifeste, "r", encoding="utf-8") as f:
        manifeste = json.load(f)
    with open(chemin_sig, "r", encoding="utf-8") as f:
        enveloppe = json.load(f)
    with open(args.pk, "r", encoding="utf-8") as f:
        pk_bytes = bytes.fromhex(f.read().strip())

    # 0. Verification stricte du contexte cryptographique et du domaine
    if enveloppe.get("domain") != MANIFEST_DOMAIN:
        print(f"ECHEC : domaine d'enveloppe inattendu ({enveloppe.get('domain')!r} != {MANIFEST_DOMAIN!r}).")
        sys.exit(1)
    if enveloppe.get("alg") != EXPECTED_ALG:
        print(f"ECHEC : algorithme inattendu ({enveloppe.get('alg')!r} != {EXPECTED_ALG!r}).")
        sys.exit(1)
    if not enveloppe.get("schema_version"):
        print("ECHEC : schema_version manquant ou invalide dans la signature.")
        sys.exit(1)
    if not getattr(args, "domaine", None):
        print("ECHEC : le parametre --domaine est obligatoire pour verifier un manifeste.")
        sys.exit(1)
    domaine_attendu = valider_domaine_sss(args.domaine)
    if manifeste.get("domain_sss") != domaine_attendu:
        print(f"ECHEC : domaine du manifeste ({manifeste.get('domain_sss')!r}) != domaine attendu ({domaine_attendu!r}).")
        sys.exit(1)
    key_epoch = enveloppe.get("key_epoch")
    min_epoch = getattr(args, "min_epoch", 1)
    if not isinstance(key_epoch, int) or isinstance(key_epoch, bool) or key_epoch < min_epoch:
        print(f"ECHEC : key_epoch invalide ou obsolete ({key_epoch!r} < {min_epoch}).")
        sys.exit(1)

    # 1. Verification de l'empreinte canonique JCS
    payload_sha256_calcule = hashlib.sha256(jcs.canonicalize(manifeste)).hexdigest()
    if payload_sha256_calcule != enveloppe.get("payload_sha256"):
        print("ECHEC : le SHA-256 de sss-manifest.json ne correspond pas a sss-manifest.json.sig.")
        sys.exit(1)

    # 2. Verification de la signature ML-DSA-65
    header_a_verifier = {
        "schema_version": enveloppe["schema_version"],
        "domain": enveloppe["domain"],
        "alg": enveloppe["alg"],
        "key_epoch": enveloppe["key_epoch"],
        "payload_sha256": enveloppe["payload_sha256"],
    }
    signing_input = jcs.canonicalize(header_a_verifier)
    sig_bytes = bytes.fromhex(enveloppe["signature"])

    if not ML_DSA_65.verify(pk_bytes, signing_input, sig_bytes):
        print("ECHEC : signature cryptographique ML-DSA-65 invalide.")
        sys.exit(1)

    # 3. Verification de l'expiration
    expires_at = datetime.datetime.strptime(manifeste["expires_at"], "%Y-%m-%dT%H:%M:%SZ").replace(
        tzinfo=datetime.timezone.utc
    )
    maintenant = datetime.datetime.now(datetime.timezone.utc)
    if maintenant >= expires_at:
        print(f"ECHEC : manifeste expire depuis {manifeste['expires_at']}.")
        sys.exit(1)

    # 4. Verification de chaque fichier declare (avec rejet des liens symboliques)
    racine_reelle = os.path.realpath(racine_abs)
    fichiers = manifeste.get("files", {})
    for chemin_rel, hash_attendu in fichiers.items():
        chemin_local = os.path.abspath(os.path.join(racine_abs, chemin_rel.lstrip("/")))
        if os.path.islink(chemin_local):
            print(f"ECHEC : lien symbolique interdit -> {chemin_rel}")
            sys.exit(1)
        chemin_reel = os.path.realpath(chemin_local)
        if not chemin_reel.startswith(racine_reelle + os.sep) or not os.path.isfile(chemin_local):
            print(f"ECHEC : fichier manquant ou hors racine -> {chemin_rel}")
            sys.exit(1)
        hash_reel = sha256_fichier(chemin_local)
        if hash_reel != hash_attendu:
            print(f"ECHEC : fichier modifie ou corrompu -> {chemin_rel}")
            sys.exit(1)

    # 5. Rejet de tout lien symbolique ou fichier supplementaire absent du manifeste
    fichiers_ignores = {"/sss-manifest.json", "/sss-manifest.json.sig"}
    for dossier_courant, noms_dossiers, noms_fichiers in os.walk(racine_abs, followlinks=False):
        for d in noms_dossiers:
            chemin_dir = os.path.join(dossier_courant, d)
            if os.path.islink(chemin_dir):
                print(f"ECHEC : lien symbolique de repertoire interdit -> {d}")
                sys.exit(1)
        for nom in noms_fichiers:
            chemin_complet = os.path.join(dossier_courant, nom)
            if os.path.islink(chemin_complet):
                print(f"ECHEC : lien symbolique interdit -> {nom}")
                sys.exit(1)
            rel_posix = "/" + os.path.relpath(chemin_complet, racine_abs).replace(os.sep, "/")
            if rel_posix in fichiers_ignores:
                continue
            if rel_posix not in fichiers:
                print(f"ECHEC : fichier supplementaire non declare dans le manifeste -> {rel_posix}")
                sys.exit(1)

    print(f"VERIFICATION OK : sss://{manifeste['domain_sss']} ({len(fichiers)} fichier(s) integre(s))")
    print(f"Signature ML-DSA-65 valide | Expire le : {manifeste['expires_at']}")


def construire_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Outil CLI client Triple S (sss://) — Generation de cles, empaquetage et verification ML-DSA-65."
    )
    sub = parser.add_subparsers(dest="commande", required=True)

    # Commande init
    p_init = sub.add_parser("init", help="Genere la paire de cles client ML-DSA-65.")
    p_init.add_argument("--cle", default=FICHIER_CLE_PRIVEE, help="Chemin cle privee (.sk)")
    p_init.add_argument("--pk", default=FICHIER_CLE_PUBLIQUE, help="Chemin cle publique (.pk.hex)")
    p_init.add_argument("--force", action="store_true", help="Ecrase et regenere les cles existantes")
    p_init.set_defaults(func=cmd_init)

    # Commande pack
    p_pack = sub.add_parser("pack", help="Genere et signe sss-manifest.json pour un dossier statique.")
    p_pack.add_argument("domaine", help="Nom de domaine .sss (ex: clinique.sss)")
    p_pack.add_argument("dossier", nargs="?", default="dist", help="Dossier statique a empaqueter (defaut: dist)")
    p_pack.add_argument("--jours", type=int, choices=DUREES_AUTORISEES, default=None, help="Duree de validite en jours : 30, 60 ou 90 (menu interactif si omis)")
    p_pack.add_argument("--epoch", type=int, default=DEFAULT_KEY_EPOCH, help="Version de cle key_epoch (defaut: 1)")
    p_pack.add_argument("--cle", default=FICHIER_CLE_PRIVEE, help="Chemin cle privee (.sk)")
    p_pack.add_argument("--pk", default=FICHIER_CLE_PUBLIQUE, help="Chemin cle publique (.pk.hex)")
    p_pack.set_defaults(func=cmd_pack)

    # Commande verify
    p_ver = sub.add_parser("verify", help="Controle en local les empreintes SHA-256 et la signature ML-DSA-65.")
    p_ver.add_argument("dossier", nargs="?", default="dist", help="Dossier statique a verifier (defaut: dist)")
    p_ver.add_argument("--pk", default=FICHIER_CLE_PUBLIQUE, help="Chemin cle publique (.pk.hex)")
    p_ver.add_argument("--domaine", required=True, help="Nom de domaine .sss attendu (obligatoire)")
    p_ver.add_argument("--min-epoch", type=int, default=1, help="Version minimale key_epoch acceptee (anti-rollback, defaut: 1)")
    p_ver.set_defaults(func=cmd_verify)

    return parser


if __name__ == "__main__":
    # Retrocompatibilite : permet d'appeler `python sss_pack.py domaine.sss [dist]` directement
    if len(sys.argv) > 1 and sys.argv[1] not in {"init", "pack", "verify", "-h", "--help"}:
        sys.argv.insert(1, "pack")

    parser = construire_parser()
    args = parser.parse_args()
    args.func(args)