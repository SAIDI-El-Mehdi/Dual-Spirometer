# SpiroSync — Rapport PFE LaTeX

## Structure du projet

```
SpiroSync_Rapport/
├── main.tex                     ← Orchestrateur principal
├── references.bib               ← Bibliographie (24 entrées)
├── Makefile                     ← Compilation automatisée
├── images/                      ← Figures (à fournir)
│   ├── logo_ensa.png
│   └── logo_ibz.png
└── chapters/
    ├── couverture.tex           ← Page de garde
    ├── remerciements.tex
    ├── resume.tex               ← Résumé FR + Abstract EN
    ├── ch01_introduction.tex
    ├── ch02_analyse_besoin.tex
    ├── ch03_hardware.tex        ← Chapitre principal hardware
    ├── ch04_backend.tex         ← Serveur FastAPI
    ├── ch05_frontend.tex        ← Interface web
    ├── ch06_simulation.tex      ← MATLAB/Simulink
    ├── ch07_tests_validation.tex
    └── ch08_conclusion.tex
```

## Compilation

Prérequis : TeX Live 2023+ avec biber et makeglossaries.

```bash
make          # compilation complète (4 passes)
make clean    # nettoyage des fichiers auxiliaires
```

Ou manuellement :
```bash
pdflatex -shell-escape main
biber main
pdflatex -shell-escape main
pdflatex -shell-escape main
makeglossaries main
pdflatex -shell-escape main
```

## Images requises

Placer dans `images/` :
- `logo_ensa.png` : logo ENSA Agadir (fourni séparément)
- `logo_ibz.png` : logo Université Ibn Zohr (fourni séparément)

## Note sur la partie mécanique

Les sections relatives à la fabrication du tube de Venturi
(plans de définition, gammes d'usinage, tolérances) sont marquées
`À compléter` et seront intégrées dans la révision suivante.
