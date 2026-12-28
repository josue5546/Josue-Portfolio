# Analyse financière SQL

[**Script consolidé — Rexel_Analyse_Financiere_KPI.sql**](./Rexel_Analyse_Financiere_KPI.sql)

Le script MySQL construit quatre vues financières, calcule les principaux KPI et vérifie leur cohérence. Il suppose que les neuf tables sources ont déjà été créées et importées dans la base `rexel_finance`. Le script n'inclut ni création de base ni chemins d'importation locaux.

- Données d'entrée : [CSV sources et guide de préparation](../01_Data_Preparation/).
- Sorties : quatre vues à exporter vers le [notebook Python](../03_Python/).

[← Retour au projet](../README.md)
