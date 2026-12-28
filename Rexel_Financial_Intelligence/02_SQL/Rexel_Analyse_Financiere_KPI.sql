-- =============================================================================
-- REXEL | INTELLIGENCE FINANCIERE
-- Modelisation SQL, indicateurs financiers et evolution du chiffre d'affaires
-- Compatible MySQL 8.x
-- =============================================================================
-- Prerequis : selectionner le schema contenant les tables financieres validees.
-- Tables : comptes_resultat, bilans, flux_tresorerie, controle_ca,
--          ventes_trimestrielles.
-- Les montants sont en millions d'euros (M EUR).
-- Les taux sont en %, les ecarts de taux en points de pourcentage.
-- Les requetes 31 a 38 reprennent les vues et controles de l'analyse.
-- Les requetes 39 et 40 permettent la consultation et la validation finale.
-- Ce script ne cree pas de base de donnees et n'importe aucun fichier.
-- =============================================================================

-- Requete 31 - Vue des etats financiers par periode
-- Les postes publies sont conserves, avec les identifiants de provenance.
-- S1 et exercice sont cumulatifs ; les bilans sont des stocks a date.
-- La periode 2026-9_mois appartient uniquement aux controles CA.
CREATE OR REPLACE VIEW vw_finances_periode AS
SELECT
    cr.periode,
    cr.annee,
    cr.date_fin,
    cr.type_periode,
    cr.nombre_mois,
    cr.base_comptable AS base_comptable_cr,
    b.base_comptable AS base_comptable_bilan,
    ft.base_comptable AS base_comptable_flux,
    cr.version_donnee AS version_cr,
    b.version_donnee AS version_bilan,
    ft.version_donnee AS version_flux,
    cr.id_source AS id_source_cr,
    b.id_source AS id_source_bilan,
    ft.id_source AS id_source_flux,
    ca.id_source AS id_source_ca,
    ca.ca_officiel_meur,
    cr.ca_meur,
    cr.cout_ventes_meur,
    cr.marge_brute_meur,
    cr.frais_adm_commerciaux_meur,
    cr.resultat_op_avant_autres_meur,
    cr.autres_produits_meur,
    cr.autres_charges_meur,
    cr.resultat_operationnel_meur,
    cr.charges_financieres_nettes_meur,
    cr.quote_part_mise_equivalence_meur,
    cr.resultat_avant_impot_meur,
    cr.impot_resultat_meur,
    cr.resultat_net_meur,
    b.goodwill_meur,
    b.immobilisations_incorporelles_meur,
    b.immobilisations_corporelles_meur,
    b.droits_utilisation_meur,
    b.actifs_non_courants_meur,
    b.stocks_meur,
    b.creances_clients_meur,
    b.tresorerie_equivalents_meur,
    b.actifs_courants_meur,
    b.total_actifs_meur,
    b.capitaux_propres_meur,
    b.dettes_financieres_non_courantes_meur,
    b.obligations_locatives_non_courantes_meur,
    b.passifs_non_courants_meur,
    b.dettes_financieres_courantes_meur,
    b.interets_courus_meur,
    b.obligations_locatives_courantes_meur,
    b.dettes_fournisseurs_meur,
    b.passifs_courants_meur,
    b.total_passifs_meur,
    b.total_capitaux_propres_passifs_meur,
    ft.resultat_operationnel_meur AS resultat_operationnel_flux_meur,
    ft.amortissements_depreciations_mises_rebut_meur,
    ft.avantages_personnel_meur,
    ft.variation_autres_provisions_meur,
    ft.autres_elements_operationnels_non_monetaires_meur,
    ft.interets_financiers_payes_meur,
    ft.interets_obligations_locatives_meur,
    ft.impot_paye_meur,
    ft.flux_avant_variation_bfr_meur,
    ft.variation_stocks_meur,
    ft.variation_creances_clients_meur,
    ft.variation_dettes_fournisseurs_meur,
    ft.variation_autres_creances_dettes_meur,
    ft.variation_bfr_meur,
    ft.flux_operationnels_nets_meur,
    ft.acquisition_immobilisations_meur,
    ft.cession_immobilisations_meur,
    ft.acquisition_filiales_nette_meur,
    ft.cession_filiales_nette_meur,
    ft.variation_placements_long_terme_meur,
    ft.flux_investissement_nets_meur,
    ft.remboursement_obligations_locatives_meur,
    ft.variation_dettes_location_financement_meur,
    ft.dividendes_payes_meur,
    ft.flux_financement_nets_meur,
    ft.variation_nette_tresorerie_meur,
    ft.tresorerie_ouverture_meur,
    ft.effet_change_tresorerie_meur,
    ft.reclassement_tresorerie_actifs_destines_cession_meur,
    ft.tresorerie_cloture_meur,
    CASE WHEN cr.base_comptable = b.base_comptable AND cr.base_comptable = ft.base_comptable THEN 1 ELSE 0 END AS base_homogene,
    CASE WHEN cr.annee >= 2019 AND cr.base_comptable = 'IFRS16' AND b.base_comptable = 'IFRS16' AND ft.base_comptable = 'IFRS16' THEN 1 ELSE 0 END AS eligible_calibrage
FROM comptes_resultat AS cr
INNER JOIN bilans AS b
    ON cr.periode = b.periode AND cr.date_fin = b.date_fin
INNER JOIN flux_tresorerie AS ft
    ON cr.periode = ft.periode AND cr.date_fin = ft.date_fin
INNER JOIN controle_ca AS ca
    ON cr.periode = ca.periode_controle AND cr.date_fin = ca.date_fin;

-- Requete 32 - Validation de la vue
-- Attendu : 19 periodes, 9 exercices, 10 S1, 1 base mixte,
-- 15 periodes eligibles au calibrage (7 exercices, 8 S1).
SELECT
    COUNT(*) AS nombre_periodes,
    SUM(CASE WHEN type_periode = 'exercice' THEN 1 ELSE 0 END) AS nombre_exercices,
    SUM(CASE WHEN type_periode = 'S1' THEN 1 ELSE 0 END) AS nombre_s1,
    SUM(CASE WHEN base_homogene = 0 THEN 1 ELSE 0 END) AS bases_mixtes,
    SUM(eligible_calibrage) AS periodes_calibrage
FROM vw_finances_periode;

-- Attendu : 2018-S1 uniquement.
SELECT periode, base_comptable_cr, base_comptable_bilan, base_comptable_flux
FROM vw_finances_periode
WHERE base_homogene = 0;

-- =============================================================================

-- Requete 33 - Vue des indicateurs financiers
-- Ratio de liquidite generale = actifs courants / passifs courants.
-- Dette nette hors locations et interets courus : dettes financieres
-- courantes + non courantes - tresorerie et equivalents.
-- Dette nette avec locations : ajout des deux obligations locatives
-- seulement si les deux montants sont disponibles (NULL sinon).
-- FCF proxy = flux operationnels nets + acquisitions d'immobilisations
-- (signe negatif). Avant cessions, M&A et remboursements locatifs.
-- Il ne s'agit pas du free cash-flow ajuste publie par Rexel.
-- BFR commercial = stocks + creances clients - dettes fournisseurs.
-- Les ratios en pourcentage ne sont pas annualises.
CREATE OR REPLACE VIEW vw_kpi_financiers AS
SELECT
    f.*,
    ROUND(100.0 * marge_brute_meur / NULLIF(ca_meur, 0), 2) AS marge_brute_pct,
    ROUND(100.0 * resultat_operationnel_meur / NULLIF(ca_meur, 0), 2) AS marge_operationnelle_pct,
    ROUND(100.0 * resultat_net_meur / NULLIF(ca_meur, 0), 2) AS marge_nette_pct,
    ROUND(1.0 * actifs_courants_meur / NULLIF(passifs_courants_meur, 0), 2) AS ratio_liquidite_generale,
    ROUND(1.0 * (actifs_courants_meur - stocks_meur) / NULLIF(passifs_courants_meur, 0), 2) AS ratio_liquidite_reduite,
    ROUND(100.0 * capitaux_propres_meur / NULLIF(total_actifs_meur, 0), 2) AS ratio_autonomie_financiere_pct,
    dettes_financieres_non_courantes_meur + dettes_financieres_courantes_meur AS dette_brute_hors_locations_meur,
    dettes_financieres_non_courantes_meur + dettes_financieres_courantes_meur - tresorerie_equivalents_meur AS dette_nette_hors_locations_meur,
    CASE WHEN obligations_locatives_non_courantes_meur IS NOT NULL AND obligations_locatives_courantes_meur IS NOT NULL
        THEN dettes_financieres_non_courantes_meur + dettes_financieres_courantes_meur
             + obligations_locatives_non_courantes_meur + obligations_locatives_courantes_meur - tresorerie_equivalents_meur
        ELSE NULL END AS dette_nette_avec_locations_meur,
    ROUND(100.0 * (dettes_financieres_non_courantes_meur + dettes_financieres_courantes_meur - tresorerie_equivalents_meur)
          / NULLIF(capitaux_propres_meur, 0), 2) AS gearing_hors_locations_pct,
    stocks_meur + creances_clients_meur - dettes_fournisseurs_meur AS bfr_commercial_meur,
    -acquisition_immobilisations_meur AS capex_meur,
    flux_operationnels_nets_meur + acquisition_immobilisations_meur AS fcf_proxy_meur,
    CASE WHEN base_comptable_cr = base_comptable_flux
        THEN ROUND(100.0 * flux_operationnels_nets_meur / NULLIF(ca_meur, 0), 2)
        ELSE NULL END AS marge_flux_operationnels_pct,
    CASE WHEN base_comptable_cr = base_comptable_flux
        THEN ROUND(100.0 * (flux_operationnels_nets_meur + acquisition_immobilisations_meur) / NULLIF(ca_meur, 0), 2)
        ELSE NULL END AS marge_fcf_proxy_pct
FROM vw_finances_periode AS f;

-- Requete 34 - Validation des KPI
-- Attendu : 19 periodes ; 3 dettes nettes avec locations non disponibles.
SELECT COUNT(*) AS nombre_periodes,
       SUM(CASE WHEN dette_nette_avec_locations_meur IS NULL THEN 1 ELSE 0 END) AS dettes_avec_locations_non_disponibles
FROM vw_kpi_financiers;

-- Les montants 2025 et S1 2026 sont des periodes distinctes.
SELECT periode, ca_meur, marge_brute_pct, marge_operationnelle_pct,
       marge_nette_pct, ratio_liquidite_generale, ratio_liquidite_reduite,
       dette_nette_hors_locations_meur, dette_nette_avec_locations_meur,
       gearing_hors_locations_pct, bfr_commercial_meur, capex_meur,
       flux_operationnels_nets_meur, fcf_proxy_meur, marge_fcf_proxy_pct
FROM vw_kpi_financiers
WHERE periode IN ('2025-exercice', '2026-S1')
ORDER BY date_fin;

-- =============================================================================

-- Requete 35 - Vue d'evolution trimestrielle du chiffre d'affaires
-- Comparaison Tn annee N / Tn annee N-1 (pas trimestre precedent).
-- Croissance nominale du CA publie, non organique, sans correction FX.
-- Les traitements IFRS 15 et versions des donnees restent visibles.
CREATE OR REPLACE VIEW vw_evolution_ca_trimestrielle AS
SELECT
    v.periode, v.annee, v.trimestre, v.date_fin,
    v.ca_publie_meur, v.version_donnee, v.id_source,
    p.periode AS periode_n_1, p.ca_publie_meur AS ca_n_1_meur,
    p.version_donnee AS version_n_1, p.id_source AS id_source_n_1,
    ROUND(100.0 * (v.ca_publie_meur - p.ca_publie_meur) /
        NULLIF(p.ca_publie_meur, 0), 2) AS croissance_ca_pct,
    CASE WHEN p.periode IS NULL THEN 'sans_historique'
         WHEN v.annee = 2018 OR v.version_donnee = 'retraitee_ifrs15' OR p.version_donnee = 'retraitee_ifrs15' THEN 'attention_IFRS15'
         ELSE 'base_publiee' END AS statut_comparaison
FROM ventes_trimestrielles AS v
LEFT JOIN ventes_trimestrielles AS p
    ON p.annee = v.annee - 1 AND p.trimestre = v.trimestre;

-- Requete 36 - Validation de l'evolution trimestrielle
-- Attendu : 39 trimestres, 35 comparaisons, 4 sans historique.
SELECT COUNT(*) AS nombre_trimestres,
       COUNT(croissance_ca_pct) AS comparaisons_disponibles,
       SUM(CASE WHEN croissance_ca_pct IS NULL THEN 1 ELSE 0 END) AS comparaisons_non_disponibles
FROM vw_evolution_ca_trimestrielle;

SELECT periode, ca_publie_meur, periode_n_1, ca_n_1_meur, croissance_ca_pct
FROM vw_evolution_ca_trimestrielle
WHERE annee = 2026
ORDER BY trimestre;

-- =============================================================================

-- Requete 37 - Vue d'evolution semestrielle et annuelle
-- Compare S1 avec S1 et exercice avec exercice de l'annee precedente.
-- La croissance de CA est nominale, non organique.
-- Une base identique ne garantit pas un perimetre d'activite constant.
-- En cas de changement IFRS ou base mixte, les variations de marge
-- sont laissees NULL ; la croissance du CA publie reste signalee.
CREATE OR REPLACE VIEW vw_evolution_financiere AS
SELECT
    k.periode, k.annee, k.date_fin, k.type_periode, k.nombre_mois,
    k.base_homogene, k.eligible_calibrage,
    k.ca_meur, k.resultat_operationnel_meur, k.resultat_net_meur,
    k.marge_operationnelle_pct, k.marge_nette_pct,
    k.flux_operationnels_nets_meur, k.fcf_proxy_meur,
    p.periode AS periode_n_1, p.ca_meur AS ca_n_1_meur,
    p.resultat_operationnel_meur AS resultat_operationnel_n_1_meur,
    p.resultat_net_meur AS resultat_net_n_1_meur,
    p.marge_operationnelle_pct AS marge_operationnelle_n_1_pct,
    p.fcf_proxy_meur AS fcf_proxy_n_1_meur,
    ROUND(100.0 * (k.ca_meur - p.ca_meur) / NULLIF(p.ca_meur, 0), 2) AS croissance_ca_pct,
    CASE WHEN k.base_homogene = 1 AND p.base_homogene = 1
              AND k.base_comptable_cr = p.base_comptable_cr
        THEN ROUND(100.0 * (CAST(k.resultat_operationnel_meur AS DECIMAL(24,8)) / NULLIF(k.ca_meur, 0)
                   - CAST(p.resultat_operationnel_meur AS DECIMAL(24,8)) / NULLIF(p.ca_meur, 0)), 2)
        ELSE NULL END AS variation_marge_operationnelle_points,
    CASE WHEN p.periode IS NULL THEN 'sans_historique'
         WHEN k.base_homogene = 0 OR p.base_homogene = 0
                  OR k.base_comptable_cr <> p.base_comptable_cr THEN 'attention_IFRS'
         ELSE 'base_comptable_identique' END AS statut_comparaison
FROM vw_kpi_financiers AS k
LEFT JOIN vw_kpi_financiers AS p
    ON p.annee = k.annee - 1 AND p.type_periode = k.type_periode;

-- Requete 38 - Validation de l'evolution financiere
-- Attendu : 19 periodes, 17 comparaisons de CA, 2 sans historique.
SELECT COUNT(*) AS nombre_periodes,
       COUNT(croissance_ca_pct) AS comparaisons_ca_disponibles,
       SUM(CASE WHEN croissance_ca_pct IS NULL THEN 1 ELSE 0 END) AS comparaisons_non_disponibles
FROM vw_evolution_financiere;

SELECT statut_comparaison, COUNT(*) AS nombre_periodes
FROM vw_evolution_financiere
GROUP BY statut_comparaison
ORDER BY statut_comparaison;

SELECT periode, periode_n_1, ca_meur, ca_n_1_meur, croissance_ca_pct,
       variation_marge_operationnelle_points, statut_comparaison
FROM vw_evolution_financiere
WHERE periode IN ('2025-exercice', '2026-S1')
ORDER BY date_fin;

-- =============================================================================
-- Requete 39 - Consultation des vues
-- =============================================================================

SHOW FULL TABLES WHERE Table_type = 'VIEW';

SELECT *
FROM vw_finances_periode
ORDER BY date_fin;

SELECT *
FROM vw_kpi_financiers
ORDER BY date_fin;

SELECT *
FROM vw_evolution_ca_trimestrielle
ORDER BY date_fin;

SELECT *
FROM vw_evolution_financiere
ORDER BY date_fin;

-- =============================================================================
-- Requete 40 - Validation globale des vues analytiques
-- Attendu : 19, 19, 39 et 19 lignes respectivement.
-- =============================================================================

SELECT 'vw_finances_periode' AS nom_vue, COUNT(*) AS nombre_lignes
FROM vw_finances_periode
UNION ALL
SELECT 'vw_kpi_financiers', COUNT(*)
FROM vw_kpi_financiers
UNION ALL
SELECT 'vw_evolution_ca_trimestrielle', COUNT(*)
FROM vw_evolution_ca_trimestrielle
UNION ALL
SELECT 'vw_evolution_financiere', COUNT(*)
FROM vw_evolution_financiere;
