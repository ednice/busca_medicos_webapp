import streamlit as st
import pandas as pd
import requests
from bs4 import BeautifulSoup
from io import BytesIO
from openpyxl import Workbook
from rapidfuzz import fuzz

def parser_cfm_by_crm(crm):
    url = f"https://www.doctoralia.com.br/registro?crm={crm}"
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        name_tag = soup.find("h1")
        address_tag = soup.find("p", class_="address")
        telefone_tag = soup.find("span", class_="phone")
        return {
            "cfm_name": name_tag.text.strip() if name_tag else "",
            "cfm_address": address_tag.text.strip() if address_tag else "",
            "cfm_phone": telefone_tag.text.strip() if telefone_tag else ""
        }
    except Exception as e:
        return {"cfm_name": "", "cfm_address": "", "cfm_phone": "", "error": str(e)}

def parser_cnes_by_crm(crm):
    url = f"https://cnes.datasus.gov.br/registro?crm={crm}"
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        name_tag = soup.find("td", {"id": "name"})
        address_tag = soup.find("td", {"id": "address"})
        telefone_tag = soup.find("td", {"id": "phone"})
        return {
            "cnes_name": name_tag.text.strip() if name_tag else "",
            "cnes_address": address_tag.text.strip() if address_tag else "",
            "cnes_phone": telefone_tag.text.strip() if telefone_tag else ""
        }
    except Exception as e:
        return {"cnes_name": "", "cnes_address": "", "cnes_phone": "", "error": str(e)}

def process_file(df):
    results = []
    for _, row in df.iterrows():
        crm = row.get("crm")
        nome_input = row.get("nome_completo")
        cfm_data = parser_cfm_by_crm(crm)
        cnes_data = parser_cnes_by_crm(crm)
        address = cfm_data.get("cfm_address") or cnes_data.get("cnes_address") or ""
        cfm_score = fuzz.ratio(nome_input.lower(), cfm_data.get("cfm_name", "").lower()) if cfm_data.get("cfm_name") else 0
        cnes_score = fuzz.ratio(nome_input.lower(), cnes_data.get("cnes_name", "").lower()) if cnes_data.get("cnes_name") else 0
        final_decision = "YES" if max(cfm_score, cnes_score) > 70 else "NO"
        decision_reason = f"CFM score={cfm_score}, CNES score={cnes_score}"
        results.append({
            "input_nome": nome_input,
            "input_crm": crm,
            "cfm_name": cfm_data.get("cfm_name", ""),
            "cfm_address": cfm_data.get("cfm_address", ""),
            "cfm_phone": cfm_data.get("cfm_phone", ""),
            "cnes_name": cnes_data.get("cnes_name", ""),
            "cnes_address": cnes_data.get("cnes_address", ""),
            "cnes_phone": cnes_data.get("cnes_phone", ""),
            "normalized_address": address,
            "final_decision": final_decision,
            "decision_reason": decision_reason
        })
    return pd.DataFrame(results)

st.title("Validador de Médicos — CFM + CNES")
st.write("Faça upload de um arquivo CSV ou Excel com colunas: nome_completo e crm.")
uploaded_file = st.file_uploader("Escolha o arquivo", type=["csv", "xlsx"])
if uploaded_file:
    try:
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
        st.write("Processando arquivo...")
        result_df = process_file(df)
        st.success("Processamento concluído!")
        st.dataframe(result_df)
        output = BytesIO()
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            result_df.to_excel(writer, index=False, sheet_name="Resultados")
        st.download_button(
            label="Baixar resultados (.xlsx)",
            data=output.getvalue(),
            file_name="resultados_medicos.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    except Exception as e:
        st.error(f"Erro ao processar arquivo: {e}")
