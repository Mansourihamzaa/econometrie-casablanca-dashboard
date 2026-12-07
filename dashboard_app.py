from pathlib import Path
import pandas as pd
import streamlit as st

# Dashboard d'affichage uniquement : aucune estimation ni aucun recalcul économétrique.
BASE_DIR = Path(__file__).resolve().parent
TABLES_DIR = BASE_DIR / "output" / "tables"
FIGURES_DIR = BASE_DIR / "output" / "figures"

RESULTS_FILE = TABLES_DIR / "resultats_statistiques_complets.xlsx"
DATA_FILE = TABLES_DIR / "base_finale_nettoyee.xlsx"

st.set_page_config(
    page_title="Dashboard économétrique – Casablanca",
    page_icon="📊",
    layout="wide",
)

st.title("📊 Dashboard économétrique – Bourse de Casablanca")
st.caption("COSUMAR • LESIEUR CRISTAL • MASI | Consultation des résultats déjà calculés")

# Vérification des fichiers attendus
missing = []
if not RESULTS_FILE.exists():
    missing.append(str(RESULTS_FILE.relative_to(BASE_DIR)))
if not FIGURES_DIR.exists():
    missing.append(str(FIGURES_DIR.relative_to(BASE_DIR)))

if missing:
    st.error("Fichier(s) ou dossier(s) introuvable(s) :")
    for item in missing:
        st.write(f"- `{item}`")
    st.info("Vérifiez que ce fichier dashboard_app.py se trouve à la racine de Projet_Econometrie.")
    st.stop()

# Chargement des résultats sauvegardés, sans recalcul
try:
    excel = pd.ExcelFile(RESULTS_FILE)
    sheet_names = excel.sheet_names
except Exception as exc:
    st.error(f"Impossible de lire le classeur des résultats : {exc}")
    st.stop()

# Indicateurs d'ensemble issus du fichier déjà produit
c1, c2, c3 = st.columns(3)
c1.metric("Feuilles de résultats", len(sheet_names))
image_files = sorted(FIGURES_DIR.glob("*.png"))
c2.metric("Graphiques disponibles", len(image_files))
c3.metric("Fichier de résultats", "Disponible" if RESULTS_FILE.exists() else "Absent")

tab_overview, tab_results, tab_data, tab_figures = st.tabs(
    ["Vue d'ensemble", "Résultats statistiques", "Base nettoyée", "Graphiques"]
)

with tab_overview:
    st.subheader("Contenu du projet")
    st.write("Ce tableau de bord affiche les fichiers générés par le script économétrique. "
             "Il ne relance pas les modèles et ne modifie pas les résultats.")
    st.markdown("**Feuilles présentes dans le classeur :**")
    for name in sheet_names:
        st.write(f"- {name}")
    st.markdown("**Dossiers utilisés :**")
    st.code("output/tables/resultats_statistiques_complets.xlsx\n"
            "output/tables/base_finale_nettoyee.xlsx\n"
            "output/figures/*.png")

with tab_results:
    st.subheader("Résultats statistiques existants")
    selected_sheet = st.selectbox("Choisir une feuille", sheet_names)
    try:
        table = pd.read_excel(RESULTS_FILE, sheet_name=selected_sheet)
        st.dataframe(table, use_container_width=True, hide_index=True)
        csv_bytes = table.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "Télécharger cette feuille en CSV",
            data=csv_bytes,
            file_name=f"{selected_sheet}.csv",
            mime="text/csv",
        )
    except Exception as exc:
        st.error(f"Erreur de lecture de la feuille : {exc}")

with tab_data:
    st.subheader("Base finale nettoyée")
    if DATA_FILE.exists():
        try:
            data = pd.read_excel(DATA_FILE)
            st.write(f"Nombre de lignes : **{len(data)}** | Nombre de colonnes : **{len(data.columns)}**")
            st.dataframe(data, use_container_width=True, hide_index=True)
            st.download_button(
                "Télécharger la base nettoyée en CSV",
                data=data.to_csv(index=False).encode("utf-8-sig"),
                file_name="base_finale_nettoyee.csv",
                mime="text/csv",
            )
        except Exception as exc:
            st.error(f"Impossible de lire la base nettoyée : {exc}")
    else:
        st.warning("Le fichier base_finale_nettoyee.xlsx est absent du dossier output/tables.")

with tab_figures:
    st.subheader("Graphiques générés")
    if not image_files:
        st.warning("Aucun fichier PNG trouvé dans output/figures.")
    else:
        # Affichage en deux colonnes pour faciliter la lecture
        for start in range(0, len(image_files), 2):
            cols = st.columns(2)
            for col, image_path in zip(cols, image_files[start:start + 2]):
                with col:
                    st.markdown(f"**{image_path.stem.replace('_', ' ')}**")
                    st.image(str(image_path), use_container_width=True)

st.sidebar.header("Informations")
st.sidebar.write("Période et observations affichées selon les fichiers sauvegardés.")
st.sidebar.caption("Mode lecture seule : aucun modèle ARIMA, VAR, Johansen ou GARCH n'est recalculé.")
