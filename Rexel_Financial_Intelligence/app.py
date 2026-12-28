"""Rexel | Plateforme d'intelligence financière (projet de portfolio)."""

from pathlib import Path
import json
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from model import simuler

st.set_page_config(
    page_title="Rexel | Intelligence financière", page_icon="📊",
    layout="wide", initial_sidebar_state="expanded"
)

DATA = Path(__file__).parent / "data"
NAVY = "#18364A"
TEAL = "#167D8D"
BLUE = "#376C9A"
GOLD = "#D49B3D"
MUTED = "#71869A"
RED = "#B65D4D"
COLORS = [TEAL, BLUE, GOLD, MUTED]

st.markdown("""
<style>
.block-container {padding-top: 2rem; padding-bottom: 2.5rem; max-width: 1440px;}
[data-testid="stMetric"] {
  background: white; border: 1px solid #DDE6EB; border-radius: 12px;
  padding: 14px 16px; box-shadow: 0 2px 6px rgba(24,54,74,.045);
}
[data-testid="stMetricLabel"] {color: #42586B;}
[data-testid="stMetricValue"] {font-size: clamp(1.35rem, 2.3vw, 2.05rem);}
[data-testid="stSidebar"] {border-right: 1px solid #DDE6EB;}
.rexel-hero {
  background: linear-gradient(110deg, #17394D, #215669);
  color: #fff; padding: 20px 26px; border-radius: 12px; margin-bottom: 18px;
}
.rexel-hero h1 {font-size: 1.8rem; color:#fff; margin:0 0 4px; padding:0;}
.rexel-hero p {color:#D8E9ED; font-size:.92rem; margin:0;}
.eyebrow {color:#527083; font-size:.76rem; letter-spacing:.09em; text-transform:uppercase; font-weight:650;}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def charger_donnees(dossier):
    noms = {
        "kpi": "historique_kpi.csv", "trimestres": "historique_ca_trimestriel.csv",
        "evolution": "evolution_financiere.csv", "previsions": "previsions_ca_trimestriel.csv",
        "estimations": "estimations_ca_annuel.csv", "performance": "performance_modeles.csv",
        "test": "test_2026.csv", "scores_test": "performance_test_2026.csv",
        "hypotheses": "hypotheses_modele.csv", "scenarios": "scenarios_2027.csv",
        "audit": "audit_vues.csv", "backtest": "backtest_previsions.csv",
    }
    manquants = [nom for nom in noms.values() if not (dossier / nom).is_file()]
    if manquants or not (dossier / "metadata.json").is_file():
        raise FileNotFoundError("Exports Python manquants : " + ", ".join(manquants))
    d = {cle: pd.read_csv(dossier / nom, encoding="utf-8-sig") for cle, nom in noms.items()}
    for cle in ["kpi", "trimestres", "evolution", "previsions"]:
        d[cle]["date_fin"] = pd.to_datetime(d[cle]["date_fin"], errors="raise")
        d[cle] = d[cle].sort_values("date_fin").reset_index(drop=True)
    for cle, taille in [("kpi", 19), ("trimestres", 39), ("evolution", 19), ("previsions", 5)]:
        if len(d[cle]) != taille or d[cle]["periode"].nunique() != taille:
            raise ValueError(f"Taille ou clés inattendues : {cle}.")
    if len(d["estimations"]) != 2 or set(d["estimations"]["annee"]) != {2026, 2027}:
        raise ValueError("Les estimations annuelles 2026 et 2027 sont requises.")
    d["meta"] = json.loads((dossier / "metadata.json").read_text(encoding="utf-8"))
    # Les registres de sources restent facultatifs pour les exports personnalisés.
    registres = []
    for fichier in sorted((dossier / "sources").glob("Registre_Sources_*_Rexel.csv")):
        r = pd.read_csv(fichier, encoding="utf-8-sig")
        r["registre"] = fichier.stem.replace("Registre_Sources_", "").replace("_Rexel", "")
        if "url_source" in r.columns:
            r = r.rename(columns={"url_source": "url"})
        registres.append(r[["registre", "id_source", "emetteur", "document", "url", "date_consultation"]])
    d["sources"] = pd.concat(registres, ignore_index=True) if registres else pd.DataFrame()
    return d


try:
    d = charger_donnees(DATA)
except (FileNotFoundError, ValueError, KeyError) as e:
    st.error(f"Impossible de charger les données : {e}")
    st.info("Décompressez l'archive Rexel_Resultats_Python.zip dans le dossier data, puis relancez l'application.")
    st.stop()

kpi = d["kpi"]
tri = d["trimestres"]
evol = d["evolution"]
previsions = d["previsions"]
estimes = d["estimations"].set_index("annee")
meta = d["meta"]
hyp = d["hypotheses"].set_index("hypothese")["valeur"].to_dict()


def fmt(x, decimales=1, suffixe=""):
    if pd.isna(x):
        return "N/D"
    return f"{float(x):,.{decimales}f}".replace(",", " ").replace(".", ",") + suffixe


def signe(x, decimales=2, suffixe=""):
    if pd.isna(x):
        return None
    return ("+" if x > 0 else "") + fmt(x, decimales, suffixe)


def graphique(fig, ylabel, height=330, zero=True):
    fig.update_layout(
        template="plotly_white", height=height, margin=dict(l=12, r=10, t=18, b=14),
        font=dict(family="Arial", color=NAVY, size=12),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="white",
        legend=dict(orientation="h", y=1.02, yanchor="bottom", x=0),
        hovermode="x unified", separators=", ",
        xaxis=dict(showgrid=False), yaxis=dict(title_text=ylabel, gridcolor="#E9EEF2", zeroline=zero),
    )
    return fig


def tracer(df, series, ylabel, height=330):
    fig = go.Figure()
    for i, (champ, titre) in enumerate(series):
        fig.add_scatter(x=df["annee"], y=df[champ], name=titre,
                        mode="lines+markers", line=dict(color=COLORS[i], width=2.7),
                        marker=dict(size=7), connectgaps=False,
                        hovertemplate="%{y:,.2f}<extra>%{fullData.name}</extra>")
    fig.update_xaxes(dtick=1)
    return graphique(fig, ylabel, height)


def barres(df, x, series, ylabel, height=330):
    fig = go.Figure()
    for i, (champ, titre) in enumerate(series):
        fig.add_bar(x=df[x], y=df[champ], name=titre, marker_color=COLORS[i],
                    hovertemplate="%{y:,.2f}<extra>%{fullData.name}</extra>")
    fig.update_layout(barmode="group")
    if x == "annee":
        fig.update_xaxes(dtick=1)
    return graphique(fig, ylabel, height)


def afficher(fig, key):
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False}, key=key)


def csv_download(df, nom, key, label="Télécharger les données (CSV)"):
    st.download_button(label, data=df.to_csv(index=False).encode("utf-8-sig"),
                       file_name=nom, mime="text/csv", key=key)


def table(df, mapping, key=None, hauteur=None):
    sous = df[list(mapping)].rename(columns=mapping)
    # Conserver les types numériques pour le tri.
    config = {}
    for c in sous.columns:
        if pd.api.types.is_numeric_dtype(sous[c]):
            config[c] = st.column_config.NumberColumn(format="%d" if pd.api.types.is_integer_dtype(sous[c]) else "%.2f")
    st.dataframe(sous, hide_index=True, width="stretch", column_config=config,
                 key=key, **({"height": hauteur} if hauteur is not None else {}))


def periode_historique():
    type_p = st.sidebar.radio("Type de période", ["exercice", "S1"],
                              format_func=lambda x: "Exercice complet" if x == "exercice" else "1er semestre",
                              key="type_periode")
    hist = kpi.loc[kpi.type_periode.eq(type_p)].sort_values("annee").copy()
    choix = hist["annee"].astype(int).tolist()
    annee = st.sidebar.selectbox("Période de référence", choix, index=len(choix)-1,
                               key=f"annee_periode_{type_p}")
    ligne = hist.loc[hist.annee.eq(annee)].iloc[0]
    comp = evol.loc[evol.periode.eq(ligne.periode)].iloc[0]
    return type_p, hist, ligne, comp


def sources_periode(ligne):
    champs = ["id_source_cr", "id_source_bilan", "id_source_flux", "id_source_ca"]
    identifiants = [ligne[c] for c in champs]
    with st.expander("Sources de la période"):
        if not d["sources"].empty:
            selection = d["sources"].loc[d["sources"].id_source.isin(identifiants)]
            st.dataframe(
                selection[["registre", "id_source", "document", "url"]].rename(
                    columns={"registre": "Registre", "id_source": "Identifiant", "document": "Publication", "url": "Source"}),
                column_config={"Source": st.column_config.LinkColumn("Source officielle", display_text="Consulter")},
                hide_index=True, width="stretch")
        else:
            st.write(", ".join(identifiants))


with st.sidebar:
    st.markdown("### REXEL")
    st.caption("Intelligence financière")
    page = st.radio("Navigation", ["Synthèse", "Performance financière", "Prévisions",
                                   "Simulateur 2027", "Sources et méthode"], label_visibility="collapsed",
                    key="navigation")
    st.divider()

st.markdown("""
<div class="rexel-hero">
<h1>Rexel | Intelligence financière</h1>
<p>Analyse consolidée · données publiées et projections distinctes</p>
</div>
""", unsafe_allow_html=True)

if page in ("Synthèse", "Performance financière"):
    type_p, hist, ligne, comp = periode_historique()
    st.caption(f"Période sélectionnée : {ligne.periode} · Montants en millions d'euros (M€)")
    if ligne.base_homogene == 0:
        st.warning("2018-S1 : bases IFRS 16 différentes entre les états. Certaines comparaisons sont interdites.")
    elif comp.statut_comparaison == "attention_IFRS":
        st.warning("Comparaison annuelle comportant une rupture ou une différence de base comptable.")

if page == "Synthèse":
    st.header("Vue d'ensemble")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Chiffre d'affaires", fmt(ligne.ca_meur, 1, " M€"),
              signe(comp.croissance_ca_pct, 2, " %"))
    c2.metric("Marge opérationnelle", fmt(ligne.marge_operationnelle_pct, 2, " %"),
              signe(comp.variation_marge_operationnelle_points, 2, " pt"))
    c3.metric("Résultat net", fmt(ligne.resultat_net_meur, 1, " M€"))
    c4.metric("FCF proxy", fmt(ligne.fcf_proxy_meur, 1, " M€"))
    c5, c6, c7, c8 = st.columns(4)
    c5.metric("Liquidité générale", fmt(ligne.ratio_liquidite_generale, 2, "×"))
    c6.metric("Dette nette hors locations", fmt(ligne.dette_nette_hors_locations_meur, 1, " M€"))
    c7.metric("Marge nette", fmt(ligne.marge_nette_pct, 2, " %"))
    c8.metric("Trésorerie de clôture", fmt(ligne.tresorerie_cloture_meur, 1, " M€"))
    st.caption("Deltas : comparaison avec la même période de l'année précédente (CA publié et marge opérationnelle).")
    left, right = st.columns([1.13, 1])
    with left:
        st.subheader("Évolution du chiffre d'affaires")
        afficher(barres(hist, "annee", [("ca_meur", "CA publié")], "M€"), "synth_ca")
    with right:
        st.subheader("Évolution des marges")
        afficher(tracer(hist, [("marge_operationnelle_pct", "Opérationnelle"),
                                ("marge_nette_pct", "Nette")], "%"), "synth_marges")
    left, right = st.columns(2)
    with left:
        st.subheader("Génération de trésorerie")
        afficher(barres(hist, "annee", [("flux_operationnels_nets_meur", "Flux opérationnels"),
                                        ("fcf_proxy_meur", "FCF proxy")], "M€"), "synth_cash")
    with right:
        st.subheader("Dette et capitaux propres")
        afficher(tracer(hist, [("dette_nette_hors_locations_meur", "Dette nette hors locations"),
                               ("capitaux_propres_meur", "Capitaux propres")], "M€"), "synth_dette")
    sources_periode(ligne)

elif page == "Performance financière":
    st.header("Performance financière")
    debut, fin = st.slider("Fenêtre historique", min_value=int(hist.annee.min()),
                            max_value=int(hist.annee.max()),
                            value=(int(hist.annee.min()), int(hist.annee.max())), key="fenetre")
    h = hist.loc[hist.annee.between(debut, fin)]
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Rentabilité")
        afficher(tracer(h, [("marge_brute_pct", "Brute"),
                            ("marge_operationnelle_pct", "Opérationnelle"),
                            ("marge_nette_pct", "Nette")], "%"), "perf_rentabilite")
    with col2:
        st.subheader("Liquidité")
        afficher(tracer(h, [("ratio_liquidite_generale", "Générale"),
                            ("ratio_liquidite_reduite", "Réduite")], "Ratio (×)"), "perf_liquidite")
    col3, col4 = st.columns(2)
    with col3:
        st.subheader("Endettement net")
        afficher(tracer(h, [("dette_nette_hors_locations_meur", "Hors locations"),
                            ("dette_nette_avec_locations_meur", "Avec locations")], "M€"), "perf_dette")
        st.caption("Les valeurs locatives non publiées restent indisponibles, jamais assimilées à zéro.")
    with col4:
        st.subheader("Structure financière")
        afficher(tracer(h, [("ratio_autonomie_financiere_pct", "Autonomie financière"),
                            ("gearing_hors_locations_pct", "Gearing hors locations")], "%"), "perf_gearing")
    st.subheader("Flux de trésorerie et besoin en fonds de roulement")
    a, b = st.columns(2)
    with a:
        afficher(barres(h, "annee", [("flux_operationnels_nets_meur", "Flux opérationnels"),
                                     ("capex_meur", "CAPEX"),
                                     ("fcf_proxy_meur", "FCF proxy")], "M€"), "perf_cash")
    with b:
        afficher(tracer(h, [("bfr_commercial_meur", "BFR commercial")], "M€"), "perf_bfr")
    st.subheader("Données de la fenêtre sélectionnée")
    mapping = {"periode": "Période", "ca_meur": "CA (M€)", "marge_operationnelle_pct": "Marge op. (%)",
               "marge_nette_pct": "Marge nette (%)", "ratio_liquidite_generale": "Liquidité (×)",
               "dette_nette_hors_locations_meur": "Dette nette (M€)", "fcf_proxy_meur": "FCF proxy (M€)"}
    table(h, mapping, key="perf_data")
    csv_download(h, "rexel_performance.csv", "perf_csv")
    sources_periode(ligne)

elif page == "Prévisions":
    st.header("Prévisions de chiffre d'affaires")
    st.caption("Observations trimestrielles jusqu'au 30/09/2026 · prévisions de T4 2026 à T4 2027")
    a, b, c, dd = st.columns(4)
    a.metric("2026 estimé", fmt(estimes.loc[2026, "ca_estime_meur"], 1, " M€"))
    b.metric("2027 prévu", fmt(estimes.loc[2027, "ca_estime_meur"], 1, " M€"))
    c.metric("MAPE validation", fmt(d["performance"].iloc[0].mape_pct, 2, " %"))
    dd.metric("MAPE test 2026", fmt(d["scores_test"].iloc[0].mape_pct, 2, " %"))
    st.info(f"Modèle retenu : {meta['modele_retenu']}. La sélection s'appuie sur 12 prévisions à un trimestre ; le test 2026 ne contient que 3 observations.")
    annee_debut = st.slider("Afficher l'historique à partir de", 2017, 2025, 2019, key="prev_debut")
    historique = tri.loc[tri.annee.ge(annee_debut)]
    fig = go.Figure()
    fig.add_scatter(x=historique.date_fin, y=historique.ca_publie_meur,
                    name="CA publié", mode="lines+markers", line=dict(color=TEAL, width=2.8),
                    hovertemplate="%{y:,.1f} M€<extra>Publié</extra>")
    fig.add_scatter(x=[historique.date_fin.iloc[-1], previsions.date_fin.iloc[0]],
                    y=[historique.ca_publie_meur.iloc[-1], previsions.ca_prevu_meur.iloc[0]],
                    mode="lines", line=dict(color=GOLD, dash="dash", width=2.8),
                    showlegend=False, hoverinfo="skip")
    fig.add_scatter(x=previsions.date_fin, y=previsions.ca_prevu_meur,
                    name="Prévision", mode="lines+markers", line=dict(color=GOLD, dash="dash", width=2.8),
                    marker=dict(symbol="diamond"), hovertemplate="%{y:,.1f} M€<extra>Prévision</extra>")
    fig.add_vrect(x0=previsions.date_fin.iloc[0], x1=previsions.date_fin.iloc[-1], fillcolor=GOLD,
                  opacity=.09, line_width=0, layer="below")
    afficher(graphique(fig, "CA trimestriel (M€)", 410), "forecast")
    col_g, col_d = st.columns(2)
    with col_g:
        st.subheader("Comparaison des modèles")
        perf = d["performance"].sort_values("mae_meur", ascending=True)
        fig = go.Figure(go.Bar(x=perf.mae_meur, y=perf.modele, orientation="h",
                              marker_color=[TEAL if x == meta["modele_retenu"] else MUTED for x in perf.modele],
                              hovertemplate="%{x:,.2f} M€<extra></extra>"))
        fig.update_layout(yaxis=dict(autorange="reversed"), xaxis_title="MAE (M€)")
        fig = graphique(fig, "", 310)
        fig.update_yaxes(autorange="reversed", automargin=True, showgrid=False)
        afficher(fig, "mae_model")
        table(perf, {"modele":"Modèle", "mae_meur":"MAE (M€)", "mape_pct":"MAPE (%)",
                     "rmse_meur":"RMSE (M€)"}, key="model_scores")
    with col_d:
        st.subheader("Test chronologique 2026")
        test = d["test"]
        afficher(barres(test, "periode", [("ca_reel_meur", "CA publié"),
                                         ("ca_prevu_meur", "CA prévu")], "M€", 310), "test_scores")
        table(test, {"periode":"Trimestre", "ca_reel_meur":"Publié (M€)", "ca_prevu_meur":"Prévu (M€)"},
              key="test_data")
    st.subheader("Table des prévisions")
    table(previsions, {"periode":"Trimestre", "ca_prevu_meur":"CA prévu (M€)", "modele":"Modèle"},
          key="previsions_data")
    csv_download(previsions, "rexel_previsions.csv", "prev_csv")
    st.warning("2026 n'est pas un exercice publié complet ; 2027 est entièrement estimé. Aucune prévision officielle de Rexel ni intervalle de confiance.")

elif page == "Simulateur 2027":
    st.header("Simulateur financier — 2027")
    st.caption("Sensibilités illustratives, non probabilistes. Les taux centraux résultent des médianes annuelles 2019–2025.")
    ca_base = float(estimes.loc[2027, "ca_estime_meur"])
    op_base = float(hyp["marge_operationnelle_pct"])
    flux_base = float(hyp["marge_flux_operationnels_pct"])
    capex_base = float(hyp["taux_capex_pct"])
    choix = st.radio("Scénario", ["Prudent", "Central", "Favorable", "Personnalisé"],
                     index=1, horizontal=True, key="scenario")
    presets = {"Prudent": (-5.0, -1.0, -1.0, 0.0), "Central": (0.0, 0.0, 0.0, 0.0),
               "Favorable": (5.0, 1.0, 1.0, 0.0)}
    if choix == "Personnalisé":
        g1,g2 = st.columns(2)
        with g1:
            vca = st.slider("Variation du CA (%)", -15.0, 15.0, 0.0, .5, key="vca")
            vop = st.slider("Variation de marge opérationnelle (pt)", -3.0, 3.0, 0.0, .1, key="vop")
        with g2:
            vflux = st.slider("Variation de marge de flux (pt)", -3.0, 3.0, 0.0, .1, key="vflux")
            vcapex = st.slider("Variation du taux de CAPEX (pt)", -.5, 1.5, 0.0, .05, key="vcapex")
    else:
        vca, vop, vflux, vcapex = presets[choix]
    resultat = simuler(ca_base, op_base, flux_base, capex_base, vca, vop, vflux, vcapex)
    central = simuler(ca_base, op_base, flux_base, capex_base)
    st.caption(f"Hypothèses : CA {signe(vca, 1, ' %')}, marge opérationnelle {signe(vop, 1, ' pt')}, "
               f"marge de flux {signe(vflux, 1, ' pt')}, taux CAPEX {signe(vcapex, 2, ' pt')}.")
    a,b,c,dd = st.columns(4)
    a.metric("Chiffre d'affaires", fmt(resultat["ca_meur"], 1, " M€"),
             signe(resultat["ca_meur"] - central["ca_meur"], 1, " M€"))
    b.metric("Résultat opérationnel", fmt(resultat["resultat_operationnel_meur"], 1, " M€"),
             signe(resultat["resultat_operationnel_meur"] - central["resultat_operationnel_meur"], 1, " M€"))
    c.metric("Marge opérationnelle", fmt(resultat["marge_operationnelle_pct"], 2, " %"))
    dd.metric("FCF proxy", fmt(resultat["fcf_proxy_meur"], 1, " M€"),
              signe(resultat["fcf_proxy_meur"] - central["fcf_proxy_meur"], 1, " M€"))
    a,b,c = st.columns(3)
    a.metric("Flux opérationnels", fmt(resultat["flux_operationnels_meur"], 1, " M€"))
    b.metric("CAPEX", fmt(resultat["capex_meur"], 1, " M€"))
    c.metric("Taux CAPEX", fmt(resultat["taux_capex_pct"], 2, " %"))
    st.caption("Deltas exprimés par rapport au scénario central, non à un résultat historique.")
    st.subheader("Comparer les scénarios")
    comparaisons = [{"scenario": n, **simuler(ca_base, op_base, flux_base, capex_base, *vals)}
                    for n, vals in presets.items()]
    if choix == "Personnalisé":
        comparaisons.append({"scenario": choix, **resultat})
    comparaison = pd.DataFrame(comparaisons)
    champs = {"FCF proxy (M€)": "fcf_proxy_meur", "Résultat opérationnel (M€)": "resultat_operationnel_meur",
              "Chiffre d'affaires (M€)": "ca_meur"}
    indicateur = st.selectbox("Indicateur à comparer", list(champs), key="simulation_metric")
    fig = go.Figure(go.Bar(x=comparaison.scenario, y=comparaison[champs[indicateur]],
                          marker_color=[TEAL if x == choix else MUTED for x in comparaison.scenario],
                          hovertemplate="%{y:,.1f} M€<extra></extra>"))
    afficher(graphique(fig, indicateur, 330), "scenarios_chart")
    table(comparaison, {"scenario":"Scénario","ca_meur":"CA (M€)","marge_operationnelle_pct":"Marge op. (%)",
                        "resultat_operationnel_meur":"Résultat op. (M€)","fcf_proxy_meur":"FCF proxy (M€)"}, key="scenarios_data")
    scenario_export = pd.DataFrame([{"annee":2027, "scenario":choix,"variation_ca_pct":vca,
                                      "variation_marge_op_points":vop, "variation_marge_flux_points":vflux,
                                      "variation_capex_points":vcapex, **resultat}])
    csv_download(scenario_export, "rexel_scenario_2027.csv", "scenario_csv", "Exporter la simulation")
    st.warning("FCF proxy = flux opérationnels − acquisitions d'immobilisations. Avant cessions, M&A et remboursements locatifs. Ce simulateur n'est pas un modèle intégré des trois états.")

else:
    st.header("Sources et méthode")
    a,b,c = st.columns(3)
    a.metric("Périodes comptables", "19")
    b.metric("Trimestres publiés", "39")
    c.metric("Contrôles SQL/Python", "4 vues")
    st.subheader("Traçabilité des données")
    st.write("Documents financiers consolidés publiés par Rexel. Les données historiques sont issues des fichiers extraits et contrôlés dans Power Query, puis transformés en vues MySQL. Les résultats Python sont exportés sous forme de CSV.")
    if not d["sources"].empty:
        registre = st.selectbox("Registre", ["Tous"] + sorted(d["sources"].registre.unique().tolist()))
        sources = d["sources"] if registre == "Tous" else d["sources"].loc[d["sources"].registre.eq(registre)]
        st.dataframe(sources.rename(columns={"registre":"Registre", "id_source":"ID source",
                    "emetteur":"Émetteur", "document":"Publication", "url":"Lien", "date_consultation":"Consultation"}),
                     column_config={"Lien":st.column_config.LinkColumn("Source officielle", display_text="Consulter")},
                     hide_index=True, width="stretch")
    st.subheader("Contrôles de qualité")
    table(d["audit"], {"vue":"Vue", "lignes":"Lignes", "attendu":"Attendu",
                       "cles_uniques":"Clés uniques", "cles_manquantes":"Clés manquantes"}, key="audit_data")
    st.subheader("Limites méthodologiques")
    st.markdown("""
- Les exercices et S1 sont des périodes cumulées : ils ne sont pas additionnés.
- Les bilans sont des stocks à une date. 2018-S1 combine des bases comptables différentes ; les années antérieures à 2019 ne servent pas à calibrer les prévisions.
- La dette nette hors locations exclut les intérêts courus ; les obligations locatives indisponibles restent nulles.
- Le FCF proxy n'est pas le free cash-flow ajusté officiel de Rexel.
- La croissance publiée n'est pas la croissance organique et n'est pas ajustée pour le change ou les acquisitions.
- Les 12 prévisions de validation et 3 observations de test donnent une preuve limitée ; la précision à long terme n'est pas établie.
- Le modèle saisonnier naïf prolonge les mêmes trimestres de l'année précédente ; les scénarios n'ont pas de probabilité associée.
- Derniers chiffres utilisés : CA jusqu'à septembre 2026, états financiers jusqu'à juin 2026.
""")
    st.caption("Projet pédagogique indépendant ; aucune affiliation avec Rexel et aucune recommandation d'investissement.")

with st.sidebar:
    st.divider()
    st.caption("Données arrêtées au 30/09/2026 (CA) · états financiers au 30/06/2026.")
    st.caption("Projet de portfolio · analyse indépendante")
