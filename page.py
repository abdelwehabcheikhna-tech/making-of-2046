"""Crée la page web du making-of (public/index.html) à partir des posts.

    python page.py
"""
import html
import pathlib
import re
import shutil
import sys
from datetime import datetime

from making_of import DEBUT, FIN, ICI, PARIS, POSTS

DEPOT = "https://github.com/abdelwehabcheikhna-tech/making-of-2046"
PUBLIC = ICI / "public"

PAGE = """<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Journal 2046 · le making-of de TechNova</title>
<meta name="description" content="On revient de 2046, nos souvenirs s'effacent, on a une nuit pour construire le musée. Le making-of heure par heure.">
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'><rect width='16' height='16' fill='%230b1430'/><rect x='3' y='7' width='7' height='3' fill='%23f2b84b'/></svg>">
<style>
*{box-sizing:border-box;margin:0}
body{background:#0b1430;color:#eef1fa;font:18px/1.6 "Segoe UI",system-ui,sans-serif}
main,footer{max-width:820px;margin:0 auto;padding:0 24px}
h1,h2{font-family:Georgia,serif;font-weight:400;text-wrap:balance}
h1{font-size:clamp(36px,7vw,60px);line-height:1.1;padding-top:72px}
h2{font-size:clamp(25px,4.5vw,34px);line-height:1.2}
h3{font-size:18px;margin-top:20px}
a{color:#f2b84b}
a:focus-visible,summary:focus-visible{outline:3px solid #f2b84b;outline-offset:3px}
.intro{color:#c3cbe4;max-width:60ch;margin:20px 0 40px}
.jauge{display:flex;justify-content:space-between;margin-bottom:8px}
.piste{height:10px;background:#223058;margin-bottom:56px}
.piste div{height:10px;background:#f2b84b}
article{display:grid;grid-template-columns:110px 1fr;gap:24px;padding:36px 0;border-top:1px solid #223058}
.quand{color:#f2b84b;font-weight:600}
.quand small{display:block;color:#9aa6cb;font-weight:400;font-size:15px}
article p,article li{color:#c3cbe4;margin-top:10px;overflow-wrap:anywhere}
article ol{padding-left:22px}
article .mots{color:#9aa6cb;font-size:16px}
details{margin-top:18px}
summary{cursor:pointer;padding:8px 0}
footer{padding-top:36px;padding-bottom:64px;color:#c3cbe4}
@media(max-width:600px){article{grid-template-columns:1fr;gap:10px}.quand small{display:inline;margin-left:10px}h1{padding-top:48px}}
</style>
</head>
<body>
<main>
<h1>On revient de 2046. Nos souvenirs s'effacent.</h1>
<p class="intro">On a une nuit pour construire le musée des réussites de l'Humanité. Voici le journal de cette nuit, écrit heure par heure par un agent IA à partir de nos commits et des salles du musée.</p>
<div class="jauge"><span>Mémoire restante</span><span id="reste">__MEMOIRE__ %</span></div>
<div class="piste"><div id="barre" style="width:__MEMOIRE__%"></div></div>
__ARTICLES__
</main>
<footer>
<p>TechNova, FST Nouakchott · Nuit de l'Info 2026</p>
<p><a href="__DEPOT__">Voir les scripts et l'agent sur GitHub</a></p>
</footer>
<script>
const debut = __DEBUT__, fin = __FIN__;
function jauge() {
  const m = Math.max(0, Math.min(100, Math.round(100 * (fin - Date.now()) / (fin - debut))));
  document.getElementById('reste').textContent = m + ' %';
  document.getElementById('barre').style.width = m + '%';
}
jauge();
setInterval(jauge, 60000);
</script>
</body>
</html>
"""


def memoire(quand):
    return max(0, min(100, round(100 * (FIN - quand) / (FIN - DEBUT))))


def sections(texte):
    return {t.strip(): c.strip() for t, c in re.findall(r"^## (.+?)\n(.*?)(?=^## |\Z)", texte, re.S | re.M)}


def en_html(texte):
    """Paragraphes, listes numérotées et lignes de hashtags : le seul Markdown utilisé dans les posts."""
    sortie, liste = [], []
    for ligne in [l.strip() for l in texte.splitlines()] + [""]:
        point = re.match(r"\d+\.\s+(.*)", ligne)
        if point:
            liste.append(f"<li>{html.escape(point[1])}</li>")
            continue
        if liste:
            sortie.append(f"<ol>{''.join(liste)}</ol>")
            liste = []
        if ligne:
            classe = ' class="mots"' if ligne.startswith("#") else ""
            sortie.append(f"<p{classe}>{html.escape(ligne)}</p>")
    return "\n".join(sortie)


def article(fichier):
    quand = datetime.strptime(fichier.stem, "%Y-%m-%d_%Hh%M").replace(tzinfo=PARIS)
    parties = sections(fichier.read_text(encoding="utf-8"))
    journal = next((c for t, c in parties.items() if t.startswith("Journal 2046")), "")
    if not journal:
        return ""
    accroche, _, suite = journal.partition("\n")
    bloc = f"<h2>{html.escape(accroche)}</h2>\n{en_html(suite)}"
    for titre, contenu in parties.items():
        if titre.startswith("Échec"):
            bloc += f"\n<h3>{html.escape(titre)}</h3>\n{en_html(contenu)}"
        elif titre.startswith("Réel"):
            bloc += f"\n<details><summary>Le script du réel</summary>{en_html(contenu)}</details>"
    image = fichier.with_suffix(".png")
    if image.exists():
        shutil.copy(image, PUBLIC / image.name)
        bloc += f'\n<p><a href="{image.name}">Image du post</a></p>'
    return (f'<article><div class="quand">{quand:%Hh%M}<small>mémoire {memoire(quand)} %</small></div>'
            f"<div>{bloc}</div></article>")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    PUBLIC.mkdir(exist_ok=True)
    dernier = max((f.stem for f in POSTS.glob("*.md")), default=f"{DEBUT:%Y-%m-%d_%Hh%M}")
    quand = datetime.strptime(dernier, "%Y-%m-%d_%Hh%M").replace(tzinfo=PARIS)
    articles = "\n".join(filter(None, (article(f) for f in sorted(POSTS.glob("*.md"), reverse=True))))
    page = PAGE
    for cle, valeur in {"__ARTICLES__": articles, "__DEPOT__": DEPOT, "__MEMOIRE__": str(memoire(quand)),
                        "__DEBUT__": str(int(DEBUT.timestamp() * 1000)), "__FIN__": str(int(FIN.timestamp() * 1000))}.items():
        page = page.replace(cle, valeur)
    (PUBLIC / "index.html").write_text(page, encoding="utf-8")
    print(PUBLIC / "index.html")


if __name__ == "__main__":
    main()
