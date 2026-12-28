# Rexel — Plateforme d'intelligence financière et d'analyse prédictive

[← All Portfolio Projects](https://github.com/josue5546/Josue-Portfolio) | [Portfolio Website — EN / FR](https://josue5546.github.io/)

[**Accéder à l'application interactive**](https://josue-financial-intelligence.streamlit.app/)

[**Executive Summary — English (PDF)**](./04_Documentation/Executive_Summary_EN.pdf)

---

**Analyse financière | Modélisation prédictive | Business Intelligence | Simulation de scénarios**

**Outils :** Excel · Power Query · MySQL · Python · Pandas · Plotly · Streamlit · GitHub · ChatGPT

---

## 1. Présentation du projet

Ce projet indépendant consiste à développer une plateforme interactive d'intelligence financière à partir des données publiques de Rexel, entreprise française cotée sur Euronext Paris.

L'objectif est de transformer des informations financières historiques en indicateurs de performance, analyses prédictives et outils interactifs d'aide à la décision.

Le projet couvre l'ensemble du processus analytique, depuis l'extraction des données financières jusqu'au déploiement d'une application accessible en ligne.

## 2. Objectifs

- Analyser l'évolution du chiffre d'affaires et de la rentabilité.
- Évaluer la liquidité, l'endettement et les flux de trésorerie.
- Structurer et valider les données financières.
- Construire des indicateurs financiers avec SQL.
- Comparer plusieurs méthodes de prévision du chiffre d'affaires.
- Évaluer les performances des modèles prédictifs.
- Simuler différents scénarios financiers pour 2027.
- Déployer une application financière interactive avec Streamlit.

## 3. Données financières

Les données proviennent des publications financières officielles de Rexel.

Le périmètre comprend :

- Le chiffre d'affaires trimestriel.
- Les comptes de résultat.
- Les bilans financiers.
- Les tableaux de flux de trésorerie.
- Les registres de provenance des données.

Les données historiques disponibles couvrent différentes périodes à partir de 2017.

Le chiffre d'affaires trimestriel est arrêté au 30 septembre 2026 et les états financiers au 30 juin 2026.

### Validation des données

| Indicateur | Résultat |
| --- | ---: |
| Tables importées dans MySQL | 9 |
| Vues financières SQL | 4 |
| Contrôles de rapprochement | 379 |
| Rapprochements exacts | 292 |
| Écarts d'arrondi acceptés | 87 |
| Anomalies restant à vérifier | 0 |

## 4. Principaux résultats financiers

### Exercice 2025

| Indicateur | Résultat |
| --- | ---: |
| Chiffre d'affaires | 19 414,6 M€ |
| Croissance annuelle du CA publié | +0,67 % |
| Marge opérationnelle | 5,47 % |
| Résultat net | 591,4 M€ |
| FCF proxy | 650,3 M€ |
| Ratio de liquidité générale | 1,69 |

### Premier semestre 2026

| Indicateur | Résultat |
| --- | ---: |
| Chiffre d'affaires | 9 988,9 M€ |
| Croissance annuelle du CA publié | +2,19 % |
| Marge opérationnelle | 6,05 % |
| Évolution de la marge opérationnelle | +0,88 point |

Ces résultats permettent d'examiner l'évolution de la performance financière et de comparer des périodes homogènes.

## 5. Analyse prédictive

Plusieurs méthodes de prévision ont été comparées à partir des données historiques du chiffre d'affaires trimestriel.

La méthode naïve saisonnière a été retenue sur la base de ses performances lors de la validation chronologique.

| Indicateur | Validation 2023–2025 | Test T1–T3 2026 |
| --- | ---: | ---: |
| MAE | 136,93 M€ | 361,50 M€ |
| MAPE | 2,83 % | 6,78 % |
| RMSE | 195,23 M€ | 440,22 M€ |

Les performances moins favorables sur les données de test 2026 illustrent les limites du modèle face à l'évolution des conditions économiques et commerciales.

Les prévisions constituent des estimations indépendantes et non des prévisions officielles de Rexel.

## 6. Simulation financière 2027

L'application permet de comparer trois scénarios illustratifs et de modifier les hypothèses financières.

| Indicateur | Prudent | Central | Favorable |
| --- | ---: | ---: | ---: |
| Chiffre d'affaires | 19 306,8 M€ | 20 322,9 M€ | 21 339,0 M€ |
| Marge opérationnelle | 4,47 % | 5,47 % | 6,47 % |
| Résultat opérationnel | 862,6 M€ | 1 111,3 M€ | 1 380,2 M€ |
| FCF proxy | 540,1 M€ | 771,8 M€ | 1 023,8 M€ |

Ces scénarios permettent d'explorer la sensibilité des résultats aux différentes hypothèses.

Ils ne représentent pas des probabilités de réalisation ni des objectifs annoncés par l'entreprise.

## 7. Application interactive

L'application Streamlit comprend cinq pages :

| Page | Fonctionnalités |
| --- | --- |
| Synthèse | Indicateurs financiers et tendances historiques |
| Performance financière | Rentabilité, liquidité, endettement, trésorerie et BFR |
| Prévisions | Historique, prévisions et évaluation des modèles |
| Simulateur 2027 | Scénarios prédéfinis et personnalisables |
| Sources et méthode | Provenance, contrôles et limites méthodologiques |


## 8. Méthodologie

| Étape | Outils | Travaux réalisés |
| --- | --- | --- |
| Extraction | Publications officielles | Collecte des informations financières |
| Préparation | Excel, Power Query | Nettoyage, structuration et rapprochement |
| Base de données | MySQL | Importation, validation et création des vues |
| Analyse financière | SQL | Construction des indicateurs financiers |
| Modélisation | Python | Prévisions, backtesting et scénarios |
| Visualisation | Plotly, Streamlit | Développement de l'application interactive |
| Déploiement | GitHub, Streamlit Cloud | Publication de l'application en ligne |

## 9. Organisation du projet

| Dossier ou fichier | Description |
| --- | --- |
| [01_Data_Preparation](./01_Data_Preparation/) | Préparation et validation des données |
| [02_SQL](./02_SQL/) | Scripts SQL et indicateurs financiers |
| [03_Python](./03_Python/) | Notebook d'analyse et de prévision |
| [04_Documentation](./04_Documentation/) | Documentation du projet |
| [data](./data/) | Données de référence et registres de provenance utilisés par l'application |
| [.streamlit](./.streamlit/) | Configuration et lien vers l'application publique |
| [tests](./tests/) | Tests automatisés |
| [app.py](./app.py) | Application Streamlit |
| [model.py](./model.py) | Fonctions de calcul financier |
| [requirements.txt](./requirements.txt) | Dépendances Python |

Les neuf CSV d'entrée se trouvent dans [01_Data_Preparation/Raw](./01_Data_Preparation/Raw/). Les registres de provenance sont copiés à l'identique dans `data/sources/` pour le fonctionnement autonome de l'application. Le dossier `data/` contient les résultats analytiques, et non une deuxième extraction à additionner aux données sources.

Le dépôt de déploiement est conservé séparément pour héberger l'application :

[Dépôt technique — Financial Intelligence](https://github.com/josue5546/rexel-financial-intelligence)

## 10. Reproductibilité

Pour exécuter l'application localement sous Windows, ouvrir un terminal dans le dossier contenant `app.py` et exécuter :

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Le dossier `data/` contient un instantané de référence reproduit à partir des données financières, des vues SQL et des résultats de l'analyse Python.

Les fichiers peuvent être remplacés par les exports issus de l'exécution du notebook, en conservant le sous-dossier `sources/`.

L'application ne nécessite aucune connexion à une base de données distante.

### Tests automatisés

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

## 11. Utilisation de l'intelligence artificielle

ChatGPT a été utilisé comme assistant analytique et technique pour structurer le projet, développer et améliorer le code, résoudre les difficultés techniques et faciliter la communication des résultats.

J'ai réalisé les étapes pratiques d'extraction, de préparation des données, d'exécution des requêtes SQL, de validation des résultats et de déploiement de l'application.

Cette démarche vise à démontrer ma capacité à combiner intelligence artificielle générative, compétences analytiques, compréhension financière et vérification des résultats.

## 12. Sources et limites

**Source principale :** [Rexel — Site officiel](https://www.rexel.com/)

Les références détaillées des publications financières sont disponibles dans les [registres de provenance](./01_Data_Preparation/Raw/). Le [guide Power Query](./01_Data_Preparation/Guide_Preparation_Validation.md) documente les contrôles et les règles de comparabilité.

Les principales limites sont les suivantes :

- L'analyse repose sur les informations financières publiquement disponibles.
- Les résultats historiques et les prévisions sont présentés séparément.
- Les prévisions restent exposées aux changements économiques et commerciaux.
- Les scénarios financiers reposent sur des hypothèses illustratives.
- Le FCF proxy correspond aux flux opérationnels diminués des dépenses d'investissement et ne représente pas le FCF ajusté officiel de Rexel.
- Le projet ne constitue pas un modèle prévisionnel complet des trois états financiers.

---

## Avertissement

Ce projet de portfolio indépendant est réalisé à des fins pédagogiques, analytiques et professionnelles.

Il n'est ni affilié à Rexel, ni approuvé ou sponsorisé par le groupe.

Les analyses, prévisions et simulations ne constituent pas des recommandations d'investissement.

---

[← Retour à l'ensemble des projets](https://github.com/josue5546/Josue-Portfolio)
