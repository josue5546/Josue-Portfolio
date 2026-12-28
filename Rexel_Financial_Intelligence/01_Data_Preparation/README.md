# Préparation et validation des données financières

Données extraites des publications financières publiques de Rexel et préparées avec Excel / Power Query.

## Contenu

- [Fichiers sources — neuf CSV](./Raw/)
- [Guide de préparation et de validation — requêtes Power Query et résultats de référence](./Guide_Preparation_Validation.md)

## Contrôles de qualité

| Indicateur | Résultat |
| --- | ---: |
| Fichiers CSV | 9 |
| Enregistrements | 199 |
| Doublons de clés | 0 |
| Valeurs obligatoires manquantes | 0 |
| Cellules facultatives nulles conservées | 46 |
| Rapprochements exacts | 292 |
| Écarts d'arrondi acceptés | 87 |
| Anomalies hors tolérance | 0 |
| Total des rapprochements | 379 |

Les neuf CSV constituent les entrées de la préparation. Les quatre registres de provenance sont également présents dans `../data/sources/` pour permettre à l'application de les afficher sans dépendre de ce dossier. Il s'agit de copies identiques, non d'observations supplémentaires.

Le classeur Excel local n'est pas publié. Le guide contient les requêtes M et les contrôles nécessaires à sa reconstruction, sans imposer un chemin de connexion personnel.

[← Retour au projet](../README.md)
