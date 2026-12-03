"""Transforme le « Journal 2046 » d'un brouillon en image Instagram (1080 x 1350).

    python image.py posts/2026-12-03_19h38.md

La jauge de mémoire descend de 100 % (16h39) à 0 % (8h01) : elle se calcule avec l'heure du post.
Il faut Microsoft Edge ou Google Chrome.
"""
import html
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime

from making_of import DEBUT, FIN, PARIS

NAVIGATEURS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "google-chrome", "chromium", "microsoft-edge",
]

PAGE = """<!doctype html><html lang="fr"><meta charset="utf-8"><style>
*{box-sizing:border-box;margin:0}
html,body{width:1080px;height:1350px;overflow:hidden}
body{background:#0b1430;color:#eef1fa;font-family:"Segoe UI",system-ui,sans-serif;padding:96px 88px;display:flex;flex-direction:column}
.heure{font-size:38px;color:#f2b84b;font-weight:600}
h1{font-family:Georgia,serif;font-weight:400;font-size:%(taille)spx;line-height:1.12;margin:auto 0 44px;text-wrap:balance}
p{font-size:38px;line-height:1.45;color:#c3cbe4;margin-bottom:auto}
.frise{display:flex;justify-content:space-between;font-size:34px;margin-bottom:18px}
.piste{height:14px;background:#223058}
.reste{height:14px;width:%(memoire)s%%;background:#f2b84b}
.equipe{margin-top:40px;font-size:30px;color:#9aa6cb}
</style><div class="heure">%(titre)s</div><h1>%(accroche)s</h1><p>%(suite)s</p>
<div class="frise"><span>Mémoire restante</span><span>%(memoire)s %%</span></div>
<div class="piste"><div class="reste"></div></div>
<div class="equipe">TechNova, FST Nouakchott · Nuit de l'Info 2026</div></html>"""


def lire_journal(texte):
    bloc = re.search(r"^## (Journal 2046.*?)\n(.*?)(?=^## |\Z)", texte, re.S | re.M)
    if not bloc:
        sys.exit("Pas de section « ## Journal 2046 » dans ce fichier.")
    lignes = [l.strip() for l in bloc[2].splitlines() if l.strip() and not l.lstrip().startswith("#")]
    return bloc[1].strip(), lignes[0], " ".join(lignes[1:])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    source = pathlib.Path(sys.argv[1]).resolve()
    titre, accroche, suite = lire_journal(source.read_text(encoding="utf-8"))
    quand = datetime.strptime(source.stem, "%Y-%m-%d_%Hh%M").replace(tzinfo=PARIS)
    memoire = max(0, min(100, round(100 * (FIN - quand) / (FIN - DEBUT))))
    page = PAGE % {"titre": html.escape(titre), "accroche": html.escape(accroche), "suite": html.escape(suite),
                   "memoire": memoire, "taille": 92 if len(accroche) < 70 else 72}
    navigateur = next((n for n in map(shutil.which, NAVIGATEURS) if n), None)
    if not navigateur:
        sys.exit("Il faut Microsoft Edge ou Google Chrome.")
    sortie = source.with_suffix(".png")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        fichier = pathlib.Path(tmp) / "post.html"
        fichier.write_text(page, encoding="utf-8")
        subprocess.run([navigateur, "--headless", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                        f"--user-data-dir={tmp}/profil", "--window-size=1080,1350",
                        f"--screenshot={sortie}", fichier.as_uri()], capture_output=True, timeout=60)
    if not sortie.exists():
        sys.exit("Le navigateur n'a pas créé l'image.")
    print(sortie)


if __name__ == "__main__":
    main()
