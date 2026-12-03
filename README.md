# Making-of automatique · TechNova · Nuit de l'Info 2026

Le script lit les nouveaux commits de l'organisation GitHub et écrit les brouillons de l'heure dans `posts/` :
journal, réel de 15 secondes, échec de l'heure, commentaire pour une autre équipe.
**Il ne publie rien** : une personne relit, puis poste.

## Lancer

Il faut Python 3.9+ et [GitHub CLI](https://cli.github.com) connecté (`gh auth login`).

```sh
python making_of.py                                # les nouveaux commits
python making_of.py --note "la 3D a planté"        # ajoute un événement de l'heure
python making_of.py --equipe "texte de leur post"  # commentaire adapté à une autre équipe (avec Claude)
python making_of.py --boucle                       # chaque heure jusqu'à 8h01
```

## Comment ça marche

1. `gh` liste les commits de toutes les branches et les tests en échec depuis 16h39 (heure française).
2. `deja_vus.json` retient ce qui a déjà été raconté.
3. Claude Code rédige la suite de l'histoire, sans accès à aucun outil. S'il est indisponible, des textes préparés prennent le relais.
4. Les noms d'auteurs ne sont jamais lus ; e-mails, clés, pseudos et téléphones repérés sont masqués. À relire quand même.

## L'agent IA

Chaque heure, un agent Claude programmé dans l'application de bureau :

1. lit les faits nouveaux (`python making_of.py --faits`) : commits, tests en échec et lignes de `notes.txt` ;
2. écrit la suite de l'histoire dans `posts/` ;
3. crée l'image Instagram (`python image.py posts/….md`), avec une jauge « Mémoire restante » calculée selon l'heure ;
4. marque les faits comme racontés (`python making_of.py --valider`).

Une personne de l'équipe relit et publie.

## La page web

`python page.py` crée `public/index.html` à partir de `posts/`. Vercel publie ce dossier.

## La mise en ligne automatique

À la fin de chaque passage, l'agent lance `python publier.py` : il pousse les posts et la dernière version du musée, et Vercel publie.
Rien ne part si un post contient un secret, si le code du musée est cassé, ou après 8h01.
