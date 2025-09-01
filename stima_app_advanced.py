import streamlit as st
import pandas as pd

st.set_page_config(page_title="Stima Avanzata Documenti", layout="wide")

# Caricamento dati da Excel
@st.cache_data
def load_data():
    return pd.read_excel("dati_stima.xlsx")

df_dati = load_data()

# Tariffe €/h per sede
tariffe = {
    "TPIL": 22.1,
    "SoGePro": 28.5,
    "PPC": 27,
    "TPBaku": 25.7,
    "PES": 28,
    "Energeco": 31,
    "Sengim": 36,
}

st.title("📊 Stima Avanzata Ore per Documentazione Tecnica")

st.markdown("Inserisci i documenti da stimare, scegliendo parametri per ciascuno. Puoi mescolare stime veloci e dettagliate.")

# 👇 Parametri progetto globali
col1, col2 = st.columns(2)
with col1:
    durata_progetto = st.number_input("Durata del progetto (mesi)", min_value=1, value=6)
with col2:
    centro_operativo = st.selectbox("Centro operativo", tariffe.keys())

# === Input dinamico ===
st.subheader("📝 Documenti da stimare")

documenti_input = st.experimental_data_editor(
    pd.DataFrame(columns=["STIMA", "DOCUMENTO", "TOOL", "EMISSIONI", "COMPLESSITA'", "QTA"]),
    num_rows="dynamic",
    key="input_tabella"
)

# === Pulsante Calcolo ===
if st.button("🧮 Calcola Stime") and not documenti_input.empty:

    risultati = []
    tariffa = tariffe[centro_operativo]

    st.markdown("---")
    st.subheader("📈 Risultati")

    totale_quick = 0
    totale_detailed = 0
    ore_supporto = 0

    for idx, riga in documenti_input.iterrows():
        stima_tipo = riga["STIMA"]
        documento = riga["DOCUMENTO"]
        tool = riga["TOOL"]
        emissione = str(riga["EMISSIONI"])
        complessita = riga["COMPLESSITA'"]
        qta = int(riga["QTA"])

        filtro = df_dati[
            (df_dati["STIMA"] == stima_tipo)
            & (df_dati["DOCUMENTO"] == documento)
            & (df_dati["TOOL"] == tool)
            & (df_dati["EMISSIONI"].astype(str) == emissione)
            & (df_dati["COMPLESSITA'"] == complessita)
        ]

        if filtro.empty:
            risultati.append({"Tipo": stima_tipo, "Documento": documento, "Ore totali": "❌ Non trovata"})
            continue

        ore_per_doc = filtro["ORE"].values[0]
        ore_totali = ore_per_doc * qta

        if stima_tipo == "QUICK":
            totale_quick += ore_totali
        else:  # DETAILED
            totale_detailed += ore_totali

    # Ore supporto solo se c'è almeno una detailed
    if totale_detailed > 0:
        documenti_detailed = sum(documenti_input[documenti_input["STIMA"] == "DETAILED"]["QTA"])
        persone = (documenti_detailed // 150) + 1
        ore_supporto = persone * 160 * durata_progetto
        totale_detailed += ore_supporto

    # Output finale
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("⚡ Stima Veloce")
        st.write(f"Totale ore: **{totale_quick}**")
        st.write(f"Costo stimato: € **{totale_quick * tariffa:,.2f}**")

    with col2:
        st.subheader("🔍 Stima Dettagliata")
        st.write(f"Totale ore (incluso supporto): **{totale_detailed}**")
        st.write(f"Costo stimato: € **{totale_detailed * tariffa:,.2f}**")

    # Differenza
    diff_ore = totale_detailed - totale_quick
    diff_eur = (totale_detailed - totale_quick) * tariffa

    st.markdown("---")
    st.subheader("📊 Confronto")
    st.write(f"🔁 Differenza ore: **{diff_ore:+} h**")
    st.write(f"💰 Differenza costi: **€ {diff_eur:+,.2f}**")
