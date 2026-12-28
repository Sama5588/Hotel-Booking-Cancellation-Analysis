# Analyse des annulations de réservations hôtelières

Comprendre pourquoi des clients annulent, repérer les réservations à risque et chiffrer une action commerciale, à partir de 119 390 réservations de deux hôtels portugais (2015-2017).

## Résultats

- **37,0 %** des réservations sont annulées (27,5 % sans les lignes identiques) ; 86 % des annulations tombent plus d'une semaine avant l'arrivée.
- L'acompte non remboursable ne réduit **pas** les annulations dans ces données : ces réservations sont annulées à 99,4 %, une anomalie à éclaircir.
- Un modèle LightGBM testé sur une année future atteint une **AUC de 0,77**. Traiter les 20 % de réservations les plus risquées couvre 41 % des annulations.
- La reconfirmation ciblée rapporterait environ 114 000 € dans le scénario central, et en perdrait 5 700 dans le scénario prudent. Ce sont des estimations sous hypothèses.

![Évolution](outputs/figures/05_evolution.png)

## Lancer l'application

Python 3.12 ou plus récent.

```bash
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Déployer sur Streamlit Community Cloud

1. Créer un dépôt GitHub et y envoyer le contenu de ce dossier.
2. Sur [share.streamlit.io](https://share.streamlit.io), se connecter avec GitHub et créer une application à partir du dépôt.
3. Choisir la branche `main` et le fichier principal `app.py`.
4. Dans les réglages avancés, choisir Python 3.13, la version testée. Ce choix ne peut plus être changé sans supprimer puis recréer l'application. Les paquets existent aussi pour Python 3.12 et 3.14.

`packages.txt` installe `libgomp1`, une bibliothèque système dont LightGBM a besoin. Il n'y a ni clé ni mot de passe à configurer.

## Refaire l'analyse

```bash
pip install -r requirements-notebook.txt
jupyter notebook notebooks/Hotel_Booking_Analysis.ipynb
```

Le notebook régénère les données traitées, le modèle et les figures en deux minutes environ. Relancer l'application ensuite.

## Structure

```
├── app.py                    Point d'entrée de l'application
├── pages_app/                Une page par fichier
├── src/                      Préparation, tests, modèle, simulation, interface
├── notebooks/                Analyse complète, exécutée
├── data/raw, data/processed  Fichier d'origine et données de l'application
├── modeles/                  Modèle LightGBM et ses mesures
├── outputs/figures, reports  Figures et synthèse
├── requirements.txt          Dépendances de l'application
└── requirements-notebook.txt Dépendances de l'analyse
```

## Données

*Hotel Booking Demand* : Antonio, N., de Almeida, A. et Nunes, L. (2019), « Hotel booking demand datasets », *Data in Brief*, 22, 41-49.

## Auteur

SAMA Ibrahim
