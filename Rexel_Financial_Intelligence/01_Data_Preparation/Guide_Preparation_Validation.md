# Rexel — Préparation et validation des données financières

**Outil :** Excel / Power Query (langage M)  
**Unité :** millions d'euros (M€)

## 1. Périmètre et provenance

Les données ont été extraites des publications financières publiques de Rexel. Les registres de sources documentent les documents d'origine, références et liens utilisés. Les fichiers d'entrée se trouvent dans `Raw/` et les résultats de l'application dans `../data/`.

- Chiffre d'affaires trimestriel : 39 observations, de T1 2017 à T3 2026.
- Comptes de résultat, bilans et flux de trésorerie : 19 périodes par tableau, soit 10 premiers semestres (2017–2026) et 9 exercices complets (2017–2025).
- Contrôles de chiffre d'affaires : 20 périodes publiées, dont le cumul à neuf mois de 2026.
- Les données sources sont conservées sans correction des montants publiés. Les contrôles portent sur leur cohérence, leur typage et leur rapprochement.

Ce guide conserve les requêtes M de la procédure de préparation. Les résultats attendus ont été calculés indépendamment à partir des neuf fichiers CSV avec Python (arithmétique décimale), puis les contrôles ont été exécutés et vérifiés dans Power Query par le porteur du projet.

## 2. Importation et nettoyage

Créer un classeur Excel dans un dossier **extérieur** à `Raw/`. Dans Excel, sélectionner **Données > Obtenir des données > À partir d'autres sources > Requête vide**, puis ouvrir l'éditeur avancé de Power Query.

### 2.1 Paramétrage du dossier

Nommer la première requête `Dossier_Rexel` et utiliser un chemin local adapté à l'ordinateur. L'exemple ci-dessous ne doit pas être repris sans modification ; ne pas ajouter de séparateur final.

```powerquery
"C:\Donnees\Rexel\Raw"
```

Le classeur local n'est pas publié ici : le chemin de connexion dépend de l'ordinateur. Le code ci-dessous et les fichiers sources permettent de reconstruire les requêtes.

### 2.2 Fonction de lecture CSV

Créer une autre requête vide nommée `fxLireCSV`. Cette fonction reçoit le nom d'un fichier et ne s'exécute que lorsqu'une requête l'appelle.


```powerquery
(nom as text) as table =>
let
    Source = Csv.Document(
        File.Contents(Dossier_Rexel & "\" & nom),
        [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    Entetes = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Nettoye = Table.TransformColumns(
        Entetes,
        List.Transform(
            Table.ColumnNames(Entetes),
            (c) => {c, (v) => if v = null then null
                else let x = Text.Trim(Text.From(v)) in if x = "" then null else x,
                type nullable text}
        )
    ),
    Colonnes = Table.ColumnNames(Nettoye),
    Types = List.Transform(Colonnes, (c) =>
        {c,
            if List.Contains({"date_fin", "date_consultation"}, c) then type date
            else if List.Contains({"annee", "trimestre", "nombre_trimestres", "nombre_mois", "page_pdf"}, c) then Int64.Type
            else if Text.EndsWith(c, "_meur") then Currency.Type
            else type text
        }),
    Donnees = Table.TransformColumnTypes(Nettoye, Types, "en-US")
in
    Donnees
```

La fonction utilise le séparateur virgule, l'encodage UTF-8 et la culture `en-US` pour interpréter le point décimal et les dates ISO. Les espaces superflus sont supprimés et les champs vides deviennent `null`. Les montants financiers sont convertis en nombres décimaux fixes. Les signes des charges et décaissements sont conservés. Aucune ligne financière n'est supprimée.

### 2.3 Création des neuf requêtes sources

Créer une requête vide par ligne et utiliser le nom et l'expression correspondants.

| Nom de requête | Expression M |
| --- | --- |
| CLEAN_Ventes_Trimestrielles | `fxLireCSV("RAW_Ventes_Trimestrielles_Rexel.csv")` |
| CLEAN_Controle_CA | `fxLireCSV("RAW_Controle_CA_Rexel.csv")` |
| CLEAN_Comptes_Resultat | `fxLireCSV("RAW_Comptes_Resultat_Rexel.csv")` |
| CLEAN_Bilans | `fxLireCSV("RAW_Bilans_Rexel.csv")` |
| CLEAN_Flux_Tresorerie | `fxLireCSV("RAW_Flux_Tresorerie_Rexel.csv")` |
| SOURCES_CA | `fxLireCSV("Registre_Sources_CA_Rexel.csv")` |
| SOURCES_Resultat | `fxLireCSV("Registre_Sources_Resultat_Rexel.csv")` |
| SOURCES_Bilan | `fxLireCSV("Registre_Sources_Bilan_Rexel.csv")` |
| SOURCES_Flux_Tresorerie | `fxLireCSV("Registre_Sources_Flux_Tresorerie_Rexel.csv")` |

Dans **Affichage**, activer la qualité, la distribution et le profil des colonnes. Choisir le profilage sur l'ensemble des données.

## 3. Contrôles de qualité

Créer la requête `CTRL_Qualite`.


```powerquery
let
    Audit = (nom as text, t as table, cle as text, facultatives as list) as record =>
        let
            Colonnes = Table.ColumnNames(t),
            Lignes = Table.RowCount(t),
            Erreurs = Table.RowCount(Table.SelectRowsWithErrors(t)),
            // Remove error rows only from this temporary AUDIT calculation.
            // No rows are removed from any CLEAN query.
            SansErreur = Table.RemoveRowsWithErrors(t),
            NbSansErreur = Table.RowCount(SansErreur),
            NbNulls = (cols as list) as number => List.Sum(
                List.Transform(cols, (c) =>
                    NbSansErreur - List.NonNullCount(Table.Column(SansErreur, c))
                )
            ),
            Doublons = NbSansErreur - Table.RowCount(
                Table.Distinct(Table.SelectColumns(SansErreur, {cle}))
            )
        in
            [nom_table=nom, lignes=Lignes, colonnes=List.Count(Colonnes),
             lignes_erreur=Erreurs, cles_dupliquees=Doublons,
             valeurs_vides=NbNulls(Colonnes),
             valeurs_obligatoires_vides=NbNulls(List.Difference(Colonnes, facultatives))],
    Resultat = Table.FromRecords({
        Audit("CLEAN_Ventes_Trimestrielles", CLEAN_Ventes_Trimestrielles, "periode", {}),
        Audit("CLEAN_Controle_CA", CLEAN_Controle_CA, "periode_controle", {}),
        Audit("CLEAN_Comptes_Resultat", CLEAN_Comptes_Resultat, "periode", {"quote_part_mise_equivalence_meur"}),
        Audit("CLEAN_Bilans", CLEAN_Bilans, "periode", {"droits_utilisation_meur", "obligations_locatives_non_courantes_meur", "obligations_locatives_courantes_meur"}),
        Audit("CLEAN_Flux_Tresorerie", CLEAN_Flux_Tresorerie, "periode", {"interets_obligations_locatives_meur", "remboursement_obligations_locatives_meur", "variation_dettes_location_financement_meur", "dividendes_payes_meur", "reclassement_tresorerie_actifs_destines_cession_meur"}),
        Audit("SOURCES_CA", SOURCES_CA, "id_source", {}),
        Audit("SOURCES_Resultat", SOURCES_Resultat, "id_source", {}),
        Audit("SOURCES_Bilan", SOURCES_Bilan, "id_source", {}),
        Audit("SOURCES_Flux_Tresorerie", SOURCES_Flux_Tresorerie, "id_source", {})
    })
in
    Resultat
```

### Résultats de référence

| Requête | Lignes | Colonnes | Cellules facultatives nulles |
| --- | ---: | ---: | ---: |
| CLEAN_Ventes_Trimestrielles | 39 | 7 | 0 |
| CLEAN_Controle_CA | 20 | 7 | 0 |
| CLEAN_Comptes_Resultat | 19 | 21 | 11 |
| CLEAN_Bilans | 19 | 28 | 9 |
| CLEAN_Flux_Tresorerie | 19 | 38 | 26 |
| SOURCES_CA | 48 | 7 | 0 |
| SOURCES_Resultat | 11 | 9 | 0 |
| SOURCES_Bilan | 13 | 10 | 0 |
| SOURCES_Flux_Tresorerie | 11 | 9 | 0 |
| **Total** | **199** | — | **46** |

Les neuf requêtes ne contiennent aucune ligne en erreur de typage, aucune clé primaire dupliquée et aucune cellule obligatoire vide. Les 199 lignes comprennent 116 enregistrements financiers (contrôles de CA compris) et 83 entrées de provenance.

Le minimum du CA trimestriel est de 2 820,4 M€ (T2 2020) et le maximum de 5 452,9 M€ (T3 2026). Les 46 cellules nulles sont facultatives : ne pas les remplacer globalement par zéro.

## 4. Traçabilité des sources et alignement des périodes

Créer la requête `CTRL_Liens`.


```powerquery
let
    Manquants = (a as table, ka as list, b as table, kb as list) as number =>
        Table.RowCount(Table.NestedJoin(a, ka, b, kb, "correspondance", JoinKind.LeftAnti)),
    Controle19 = Table.SelectRows(CLEAN_Controle_CA, each [type_periode] <> "9_mois"),
    Resultat = Table.FromRecords({
        [controle="Ventes -> SOURCES_CA", non_correspondances=Manquants(CLEAN_Ventes_Trimestrielles, {"id_source"}, SOURCES_CA, {"id_source"})],
        [controle="Controle CA -> SOURCES_CA", non_correspondances=Manquants(CLEAN_Controle_CA, {"id_source"}, SOURCES_CA, {"id_source"})],
        [controle="CR -> SOURCES_Resultat", non_correspondances=Manquants(CLEAN_Comptes_Resultat, {"id_source"}, SOURCES_Resultat, {"id_source"})],
        [controle="Bilan -> SOURCES_Bilan", non_correspondances=Manquants(CLEAN_Bilans, {"id_source"}, SOURCES_Bilan, {"id_source"})],
        [controle="Flux -> SOURCES_Flux_Tresorerie", non_correspondances=Manquants(CLEAN_Flux_Tresorerie, {"id_source"}, SOURCES_Flux_Tresorerie, {"id_source"})],
        [controle="CR -> Bilan (periode et date)", non_correspondances=Manquants(CLEAN_Comptes_Resultat, {"periode","date_fin"}, CLEAN_Bilans, {"periode","date_fin"})],
        [controle="Bilan -> CR (periode et date)", non_correspondances=Manquants(CLEAN_Bilans, {"periode","date_fin"}, CLEAN_Comptes_Resultat, {"periode","date_fin"})],
        [controle="CR -> Flux (periode et date)", non_correspondances=Manquants(CLEAN_Comptes_Resultat, {"periode","date_fin"}, CLEAN_Flux_Tresorerie, {"periode","date_fin"})],
        [controle="Flux -> CR (periode et date)", non_correspondances=Manquants(CLEAN_Flux_Tresorerie, {"periode","date_fin"}, CLEAN_Comptes_Resultat, {"periode","date_fin"})],
        [controle="CR -> Controle CA (periode et date)", non_correspondances=Manquants(CLEAN_Comptes_Resultat, {"periode","date_fin"}, Controle19, {"periode_controle","date_fin"})],
        [controle="Controle CA -> CR (periode et date)", non_correspondances=Manquants(Controle19, {"periode_controle","date_fin"}, CLEAN_Comptes_Resultat, {"periode","date_fin"})]
    })
in
    Resultat
```

**Résultat attendu :** zéro enregistrement sans correspondance pour les 11 contrôles. Les 116 enregistrements financiers possèdent des identifiants de provenance valides et les trois états financiers partagent 19 couples période/date. Le contrôle de CA à neuf mois 2026 est exclu uniquement du rapprochement avec les états financiers, car aucun état correspondant n'est inclus.

Créer ensuite la requête `CTRL_Base_Comptable`.


```powerquery
let
    JointBilan = Table.NestedJoin(CLEAN_Comptes_Resultat, {"periode","date_fin"}, CLEAN_Bilans, {"periode","date_fin"}, "Bilan", JoinKind.LeftOuter),
    BaseBilan = Table.ExpandTableColumn(JointBilan, "Bilan", {"base_comptable"}, {"base_bilan"}),
    JointFlux = Table.NestedJoin(BaseBilan, {"periode","date_fin"}, CLEAN_Flux_Tresorerie, {"periode","date_fin"}, "Flux", JoinKind.LeftOuter),
    BaseFlux = Table.ExpandTableColumn(JointFlux, "Flux", {"base_comptable"}, {"base_flux"}),
    Colonnes = Table.SelectColumns(BaseFlux, {"periode","date_fin","base_comptable","base_bilan","base_flux"}),
    Ecarts = Table.SelectRows(Colonnes, each [base_comptable] <> [base_bilan] or [base_comptable] <> [base_flux])
in
    Ecarts
```

**Résultat attendu :** une période à signaler, `2018-S1`. Le compte de résultat et les flux de trésorerie sont retraités selon IFRS 16, tandis que le bilan de cette période reste sur une base antérieure à IFRS 16. Conserver cette période dans l'historique, mais ne pas utiliser de ratios qui combinent des bases incompatibles.

## 5. Rapprochement du chiffre d'affaires

Créer la requête `CTRL_Reconciliation_CA` pour comparer les sommes des trimestres avec les montants semestriels, annuels et à neuf mois publiés.


```powerquery
let
    Base = CLEAN_Controle_CA,
    AvecCalcul = Table.AddColumn(Base, "calcul", (r) =>
        let
            T = Table.SelectRows(CLEAN_Ventes_Trimestrielles,
                (q) => q[annee] = r[annee] and q[trimestre] <= r[nombre_trimestres]),
            Nb = Table.RowCount(T),
            Somme = if Nb = 0 then null else List.Sum(T[ca_publie_meur])
        in [nb_trimestres=Nb, ca_calcule_meur=Somme], type record),
    Developpe = Table.ExpandRecordColumn(AvecCalcul, "calcul", {"nb_trimestres", "ca_calcule_meur"}),
    Ecart = Table.AddColumn(Developpe, "ecart_meur", each if [ca_calcule_meur] = null then null else Number.Round([ca_calcule_meur] - [ca_officiel_meur], 1), Currency.Type),
    Statut = Table.AddColumn(Ecart, "statut", each
        if [nb_trimestres] <> [nombre_trimestres] or [ecart_meur] = null then "A verifier"
        else if [ecart_meur] = 0 then "Exact"
        else if Number.Abs([ecart_meur]) <= 0.1 then "Arrondi"
        else "A verifier", type text),
    Resultat = Table.SelectColumns(Statut, {"periode_controle","date_fin","nombre_trimestres","nb_trimestres","ca_calcule_meur","ca_officiel_meur","ecart_meur","statut"})
in
    Resultat
```

### Résultats de référence

20 contrôles : 16 exacts, 4 écarts d'arrondi acceptés et 0 écart hors tolérance.

| Période | Calculé (M€) | Publié (M€) | Écart (M€) |
| --- | ---: | ---: | ---: |
| 2019-S1 | 6 799,4 | 6 799,5 | −0,1 |
| 2019-exercice | 13 742,2 | 13 742,3 | −0,1 |
| 2020-S1 | 6 045,7 | 6 045,6 | +0,1 |
| 2022-exercice | 18 701,7 | 18 701,6 | +0,1 |

Le cumul à neuf mois 2026 est de 15 441,8 M€. Il n'existe pas de total annuel 2026 publié dans le périmètre. Conserver les montants trimestriels publiés et les totaux officiels pour les analyses semestrielles et annuelles.

## 6. Rapprochement des états financiers

Créer la requête `CTRL_Reconciliation_Financiere`. Elle rapproche les sous-totaux du compte de résultat, du bilan et des flux de trésorerie, ainsi que plusieurs liens entre les états financiers.


```powerquery
let
    Z = (x as nullable number) as number => if x = null then 0 else x,
    Controle = (p as text, bloc as text, libelle as text, calc as number, publie as number, tol as number) as record =>
        let
            E = Number.Round(calc - publie, 1),
            Statut = if E = 0 then "Exact" else if Number.Abs(E) <= tol then "Arrondi" else "A verifier"
        in [periode=p, bloc=bloc, controle=libelle, calcule_meur=calc, publie_meur=publie, ecart_meur=E, tolerance_meur=tol, statut=Statut],
    J1 = Table.NestedJoin(CLEAN_Comptes_Resultat, {"periode","date_fin"}, CLEAN_Bilans, {"periode","date_fin"}, "BIL", JoinKind.LeftOuter),
    J2 = Table.NestedJoin(J1, {"periode","date_fin"}, CLEAN_Flux_Tresorerie, {"periode","date_fin"}, "FT", JoinKind.LeftOuter),
    J3 = Table.NestedJoin(J2, {"periode","date_fin"}, CLEAN_Controle_CA, {"periode_controle","date_fin"}, "CA", JoinKind.LeftOuter),
    Tests = List.Combine(List.Transform(Table.ToRecords(J3), (r) =>
        let
            p = r[periode],
            b = r[BIL]{0},
            f = r[FT]{0},
            c = r[CA]{0},
            AnneePrecedente = r[annee]-1,
            BilanPrecedent = Table.SelectRows(CLEAN_Bilans, (x) => x[annee] = AnneePrecedente and x[type_periode] = "exercice"),
            TCR = {
                Controle(p,"CR","marge_brute",r[ca_meur]+r[cout_ventes_meur],r[marge_brute_meur],0.1),
                Controle(p,"CR","resultat_op_avant_autres",r[marge_brute_meur]+r[frais_adm_commerciaux_meur],r[resultat_op_avant_autres_meur],0.1),
                Controle(p,"CR","resultat_operationnel",r[resultat_op_avant_autres_meur]+r[autres_produits_meur]+r[autres_charges_meur],r[resultat_operationnel_meur],0.1),
                Controle(p,"CR","resultat_avant_impot",r[resultat_operationnel_meur]+r[charges_financieres_nettes_meur]+Z(r[quote_part_mise_equivalence_meur]),r[resultat_avant_impot_meur],0.1),
                Controle(p,"CR","resultat_net",r[resultat_avant_impot_meur]+r[impot_resultat_meur],r[resultat_net_meur],0.1)
            },
            TBIL = {
                Controle(p,"BIL","actifs",b[actifs_non_courants_meur]+b[actifs_courants_meur],b[total_actifs_meur],0.1),
                Controle(p,"BIL","passifs",b[passifs_non_courants_meur]+b[passifs_courants_meur],b[total_passifs_meur],0.1),
                Controle(p,"BIL","capitaux_et_passifs",b[capitaux_propres_meur]+b[total_passifs_meur],b[total_capitaux_propres_passifs_meur],0.1),
                Controle(p,"BIL","egalite_bilan",b[total_actifs_meur],b[total_capitaux_propres_passifs_meur],0.1)
            },
            TFT = {
                Controle(p,"FT","flux_avant_bfr",List.Sum({f[resultat_operationnel_meur],f[amortissements_depreciations_mises_rebut_meur],f[avantages_personnel_meur],f[variation_autres_provisions_meur],f[autres_elements_operationnels_non_monetaires_meur],f[interets_financiers_payes_meur],Z(f[interets_obligations_locatives_meur]),f[impot_paye_meur]}),f[flux_avant_variation_bfr_meur],0.4),
                Controle(p,"FT","variation_bfr",f[variation_stocks_meur]+f[variation_creances_clients_meur]+f[variation_dettes_fournisseurs_meur]+f[variation_autres_creances_dettes_meur],f[variation_bfr_meur],0.2),
                Controle(p,"FT","flux_operationnels",f[flux_avant_variation_bfr_meur]+f[variation_bfr_meur],f[flux_operationnels_nets_meur],0.1),
                Controle(p,"FT","flux_investissement",List.Sum({f[acquisition_immobilisations_meur],f[cession_immobilisations_meur],f[acquisition_filiales_nette_meur],f[cession_filiales_nette_meur],f[variation_placements_long_terme_meur]}),f[flux_investissement_nets_meur],0.3),
                Controle(p,"FT","variation_nette_tresorerie",f[flux_operationnels_nets_meur]+f[flux_investissement_nets_meur]+f[flux_financement_nets_meur],f[variation_nette_tresorerie_meur],0.2),
                Controle(p,"FT","tresorerie_cloture",f[tresorerie_ouverture_meur]+f[variation_nette_tresorerie_meur]+f[effet_change_tresorerie_meur]+Z(f[reclassement_tresorerie_actifs_destines_cession_meur]),f[tresorerie_cloture_meur],0.2),
                Controle(p,"FT","resultat_operationnel_vs_cr",f[resultat_operationnel_meur],r[resultat_operationnel_meur],0.1),
                Controle(p,"FT","tresorerie_cloture_vs_bilan",f[tresorerie_cloture_meur],b[tresorerie_equivalents_meur],0)
            },
            TOuverture = if Table.RowCount(BilanPrecedent)=1 then
                {Controle(p,"FT","tresorerie_ouverture_vs_bilan_n_moins_1",f[tresorerie_ouverture_meur],BilanPrecedent{0}[tresorerie_equivalents_meur],0)}
                else {},
            TCA = {Controle(p,"CA_CR","ca_cr_vs_controle",r[ca_meur],c[ca_officiel_meur],0)}
        in
            List.Combine({TCR,TBIL,TFT,TOuverture,TCA})
    )),
    Resultat = Table.FromRecords(Tests),
    Types = Table.TransformColumnTypes(Resultat, {{"calcule_meur",Currency.Type},{"publie_meur",Currency.Type},{"ecart_meur",Currency.Type},{"tolerance_meur",Currency.Type}}, "en-US")
in
    Types
```

Cette requête doit contenir 359 contrôles : 276 exacts, 83 arrondis acceptés et aucun écart hors tolérance.

Créer la vue de synthèse `CTRL_Synthese_Financiere`.


```powerquery
let
    Resultat = Table.Group(CTRL_Reconciliation_Financiere, {"bloc","statut"}, {{"nombre_controles", each Table.RowCount(_), Int64.Type}})
in
    Resultat
```

### Synthèse consolidée des contrôles

| Bloc | Exact | Arrondi | À vérifier | Total |
| --- | ---: | ---: | ---: | ---: |
| CR — Compte de résultat | 76 | 19 | 0 | 95 |
| BIL — Bilan | 59 | 17 | 0 | 76 |
| FT — Flux de trésorerie | 122 | 47 | 0 | 169 |
| CA_CR — CA et compte de résultat | 19 | 0 | 0 | 19 |
| CA_TRI — CA trimestriel (requête séparée) | 16 | 4 | 0 | 20 |
| **Total** | **292** | **87** | **0** | **379** |

Les tolérances dépendent de l'identité comptable et du nombre de montants arrondis. L'écart maximal observé est de 0,2 M€ (flux de trésorerie avant variation du BFR, exercice 2019). Le résultat opérationnel 2019 diffère de 0,1 M€ entre le compte de résultat et les flux de trésorerie ; les montants publiés restent inchangés.

Le zéro n'est utilisé localement que dans les calculs pour lesquels certaines lignes ne sont pas présentées séparément. Il ne remplace jamais systématiquement les valeurs nulles sources. Le total publié des flux de financement intervient dans le rapprochement de trésorerie ; le détail de toutes ses composantes n'a pas été extrait. Il ne s'agit pas d'un audit exhaustif de chacun des postes de financement.

## 7. Règles de modélisation et limites

- Le CA trimestriel constitue un flux par trimestre. Les résultats et les flux de trésorerie présentés à S1 et à l'exercice sont cumulatifs : ne pas les additionner.
- Pour les postes de flux additifs, un S2 isolé peut être estimé en soustrayant S1 du total annuel, lorsque les deux périodes sont disponibles et comparables.
- Le bilan constitue un instantané à une date donnée : ne pas sommer les bilans ni soustraire systématiquement S1 de l'exercice.
- Les différences de versions comptables et de publication restent documentées. Les comparaisons autour de 2018 rendent nécessaires des précautions liées à IFRS 9, 15 et 16.
- Le calibrage des ratios financiers prévisionnels utilise les exercices 2019–2025. Les modèles de CA sont évalués chronologiquement, sans confondre données historiques et prévisions.
- Le CA publié n'est pas une mesure de croissance organique : les acquisitions, effets de change et changements de périmètre peuvent affecter sa comparaison.
- La validation quantitative ne constitue pas un audit des comptes de Rexel. Le projet est indépendant et à visée pédagogique.

## 8. Chargement et passage à MySQL

1. Vérifier les résultats des contrôles avant le chargement.
2. Sélectionner **Fermer et charger**. Les cinq requêtes financières et les quatre registres peuvent être chargés comme tables ou laissés en connexion. Charger les requêtes de contrôle pour conserver les résultats.
3. Conserver les neuf CSV d'origine. Le nettoyage ne nécessitant aucune modification des observations, les CSV d'origine ont pu être importés directement dans MySQL avec les types appropriés.
4. Si les données sont réexportées depuis Excel, contrôler l'encodage UTF-8, le séparateur virgule, le point décimal et les en-têtes.
5. Les neuf tables MySQL et les quatre vues ont été validées avant l'analyse Python. Le [script des KPI financiers](../02_SQL/Rexel_Analyse_Financiere_KPI.sql) suppose que les tables sources sont déjà créées et importées.
6. Consulter le [notebook Python](../03_Python/Rexel_Analyse_Prevision.ipynb) pour le backtesting et les prévisions. Les CSV de `../data/` sont les sorties analytiques utilisées par Streamlit.

**Critères de fin de préparation :** 199 lignes, 0 doublon de clé, 0 cellule obligatoire vide, 0 lien manquant, 379 rapprochements quantitatifs dont aucun écart hors tolérance, et 1 période de base comptable mixte explicitement signalée.

---

[Retour au projet](../README.md)

