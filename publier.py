"""Met en ligne les posts et le musée : pousse sur GitHub, puis Vercel publie.

    python publier.py            posts et musée
    python publier.py --essai    vérifie tout sans rien pousser

Rien ne part si un post contient un secret, si le code du musée est cassé, ou après 8h01.
"""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime

import page
from making_of import FIN, ICI, PARIS, POSTS, SECRETS, nettoyer

SOURCE = "https://github.com/fst-ndi2026/musee-2046.git"
COPIE = "https://github.com/abdelwehabcheikhna-tech/musee-2046-site.git"
WEB = {".html", ".css", ".js", ".mjs", ".json", ".svg", ".webp", ".png", ".jpg", ".jpeg", ".gif", ".avif", ".ico",
       ".woff2", ".woff", ".ttf", ".mp3", ".ogg", ".mp4", ".webm", ".glb", ".gltf", ".txt", ".md"}
EXCLUS = {"tools", "captures", "node_modules"}
SIGNATURE = "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
ESSAI = "--essai" in sys.argv


def git(dossier, *args):
    r = subprocess.run(["git", "-c", "credential.helper=", "-c", "credential.helper=!gh auth git-credential",
                        "-c", "core.autocrlf=false", "-C", str(dossier), *args],
                       capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise RuntimeError(f"git {args[0]} : {(r.stderr or r.stdout).strip()}")
    return r.stdout.strip()


def envoyer(dossier, message, *chemins):
    """Commit et push des chemins donnés. Renvoie False s'il n'y a rien de nouveau."""
    git(dossier, "add", "-A", "--", *chemins)
    if not git(dossier, "diff", "--cached", "--name-only"):
        return False
    if ESSAI:
        git(dossier, "reset", "-q")
        return True
    nom, mail = git(ICI, "config", "user.name"), git(ICI, "config", "user.email")
    git(dossier, "-c", f"user.name={nom}", "-c", f"user.email={mail}", "commit", "-q", "-m", message, "-m", SIGNATURE)
    git(dossier, "push", "-q", "origin", "HEAD:main")
    return True


def publier_posts():
    for post in POSTS.glob("*.md"):
        texte = post.read_text(encoding="utf-8")
        if nettoyer(texte) != texte:
            raise RuntimeError(f"{post.name} contient une donnée personnelle ou un secret : corrige-le.")
    page.main()
    # notes.txt n'est jamais envoyé : ce sont les notes brutes de l'équipe.
    nouveau = envoyer(ICI, f"Journal 2046, {datetime.now(PARIS):%Hh%M}", "posts", "public", "deja_vus.json")
    return "nouveaux posts envoyés" if nouveau else "rien de nouveau"


def verifier_musee(racine, fichiers):
    if pathlib.Path("index.html") not in fichiers:
        raise RuntimeError("pas de index.html à la racine.")
    for f in fichiers:
        if f.suffix not in {".html", ".css", ".js", ".mjs", ".json"} or f.parts[0] == "vendor":
            continue
        texte = (racine / f).read_text(encoding="utf-8")
        if re.search(r"^(<{7} |>{7} )", texte, re.M):
            raise RuntimeError(f"conflit Git non résolu dans {f.as_posix()}.")
        if re.search(SECRETS[1], texte):
            raise RuntimeError(f"une clé semble écrite dans {f.as_posix()}.")
        if f.suffix in {".js", ".mjs"} and shutil.which("node"):
            with tempfile.TemporaryDirectory() as tmp:
                module = pathlib.Path(tmp) / "test.mjs"
                module.write_text(texte, encoding="utf-8")
                r = subprocess.run(["node", "--check", str(module)], capture_output=True, text=True, encoding="utf-8")
            if r.returncode:
                raise RuntimeError(f"erreur de code dans {f.as_posix()} : {r.stderr.strip()[-300:]}")


def publier_musee():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        tmp = pathlib.Path(tmp)
        git(tmp, "clone", "-q", "--depth", "1", "-c", "core.autocrlf=false", SOURCE, "source")
        git(tmp, "clone", "-q", "--depth", "1", "-c", "core.autocrlf=false", COPIE, "copie")
        source, copie = tmp / "source", tmp / "copie"
        fichiers = [f for f in map(pathlib.Path, git(source, "-c", "core.quotepath=false", "ls-files").splitlines())
                    if f.suffix.lower() in WEB and f.parts[0] not in EXCLUS
                    and not any(p.startswith(".") for p in f.parts) and not (len(f.parts) == 1 and f.suffix == ".md")]
        verifier_musee(source, fichiers)
        for ancien in copie.iterdir():
            if ancien.name not in {".git", "vercel.json"}:
                shutil.rmtree(ancien) if ancien.is_dir() else ancien.unlink()
        for f in fichiers:
            if f.name == "vercel.json":
                continue
            (copie / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(source / f, copie / f)
        sha = git(source, "rev-parse", "--short", "HEAD")
        nouveau = envoyer(copie, f"Musée mis à jour depuis fst-ndi2026/musee-2046 ({sha})", ".")
        return f"version {sha} envoyée" if nouveau else f"déjà à jour ({sha})"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if datetime.now(PARIS) > FIN:
        print("FIN : il est plus de 8h01, rien n'est envoyé.")
        return
    erreur = False
    for nom, action in (("Posts", publier_posts), ("Musée", publier_musee)):
        try:
            print(f"{nom} : {action()}{' (essai, rien poussé)' if ESSAI else ''}")
        except (RuntimeError, OSError, UnicodeDecodeError) as e:
            erreur = True
            print(f"{nom} : NON ENVOYÉ. {e}")
    sys.exit(1 if erreur else 0)


if __name__ == "__main__":
    main()
