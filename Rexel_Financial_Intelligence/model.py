"""Calculs financiers indépendants de l'interface Streamlit."""

from math import isfinite


def simuler(ca_central, marge_op, marge_flux, taux_capex,
            variation_ca_pct=0.0, variation_op_points=0.0,
            variation_flux_points=0.0, variation_capex_points=0.0):
    """Simuler un exercice; les taux sont exprimés en % et les écarts en points."""
    valeurs = [ca_central, marge_op, marge_flux, taux_capex, variation_ca_pct,
               variation_op_points, variation_flux_points, variation_capex_points]
    if not all(isfinite(float(v)) for v in valeurs):
        raise ValueError("Les hypothèses doivent être numériques et finies.")
    ca = ca_central * (1 + variation_ca_pct / 100)
    marge_op_finale = marge_op + variation_op_points
    marge_flux_finale = marge_flux + variation_flux_points
    taux_capex_final = taux_capex + variation_capex_points
    if ca <= 0 or taux_capex_final < 0:
        raise ValueError("Le CA doit être positif et le taux de CAPEX non négatif.")
    resultat_op = ca * marge_op_finale / 100
    flux = ca * marge_flux_finale / 100
    capex = ca * taux_capex_final / 100
    return {
        "ca_meur": ca, "marge_operationnelle_pct": marge_op_finale,
        "resultat_operationnel_meur": resultat_op,
        "marge_flux_operationnels_pct": marge_flux_finale,
        "flux_operationnels_meur": flux, "taux_capex_pct": taux_capex_final,
        "capex_meur": capex, "fcf_proxy_meur": flux - capex,
    }
