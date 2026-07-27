import streamlit as st
import pandas as pd
from datetime import datetime
import os

# កំណត់ចំណងជើង និងទម្រង់ Page
st.set_page_config(page_title="គ្រប់គ្រងកសិដ្ឋានមាន់", page_icon="🐔", layout="centered")

st.title("🐔 របាយការណ៍ចំណូល-ចំណាយ ការចិញ្ចឹមមាន់")

# ហ្វាយសម្រាប់រក្សាទុកទិន្នន័យ
DATA_FILE = os.path.expanduser("~/Desktop/chicken_farm_data.csv")

# ទាញយកទិន្នន័យចាស់ប្រសិនបើមាន
if os.path.exists(DATA_FILE):
    df = pd.read_csv(DATA_FILE)
else:
    df = pd.DataFrame(columns=["កាលបរិច្ឆេទ", "ប្រភេទ", "ជំពូក", "ចំនួនទឹកប្រាក់", "រូបិយប័ណ្ណ", "បរិមាណ", "កំណត់សម្គាល់"])

# --- 1. Form សម្រាប់វាយបញ្ចូលទិន្នន័យ ---
st.header("📝 បញ្ចូលទិន្នន័យថ្មី")

with st.form("entry_form", clear_on_submit=True):
    col1, col2 = st.columns(2)
    
    with col1:
        date_val = st.date_input("កាលបរិច្ឆេទ", datetime.now())
        trans_type = st.selectbox("ប្រភេទប្រតិបត្តិការ", ["ចំណូល", "ចំណាយ"])
        
        if trans_type == "ចំណូល":
            category = st.selectbox("ជំពូកទិន្នន័យ", ["លក់មាន់សាច់", "លក់ពងមាន់", "លក់កូនមាន់", "លក់លាមកមាន់", "ផ្សេងៗ"])
        else:
            category = st.selectbox("ជំពូកទិន្នន័យ", ["ទិញចំណី", "ទិញថ្នាំ/វ៉ាក់សាំង", "ទិញកូនមាន់", "ថ្លៃទឹក/ភ្លើង", "សម្ភារៈទ្រុង", "ផ្សេងៗ"])

    with col2:
        amount = st.number_input("ចំនួនទឹកប្រាក់", min_value=0.0, step=1.0)
        currency = st.selectbox("រូបិយប័ណ្ណ", ["$", "៛"])
        quantity = st.text_input("បរិមាណ/ទម្ងន់ (ឧ. 20 ក្បាល / 5 គីឡូ)")
    
    note = st.text_area("កំណត់សម្គាល់")
    
    submitted = st.form_submit_button("💾 រក្សាទុកទិន្នន័យ")
    
    if submitted:
        if amount <= 0:
            st.error("សូមបញ្ចូលចំនួនទឹកប្រាក់ឱ្យបានត្រឹមត្រូវ!")
        else:
            new_data = {
                "កាលបរិច្ឆេទ": date_val.strftime("%Y-%m-%d"),
                "ប្រភេទ": trans_type,
                "ជំពូក": category,
                "ចំនួនទឹកប្រាក់": amount,
                "រូបិយប័ណ្ណ": currency,
                "បរិមាណ": quantity,
                "កំណត់សម្គាល់": note
            }
            df = pd.concat([df, pd.DataFrame([new_data])], ignore_index=True)
            df.to_csv(DATA_FILE, index=False)
            st.success("បានរក្សាទុកទិន្នន័យជោគជ័យ!")
            st.rerun()

# --- 2. Dashboard សរុបទិន្នន័យ និង ក្រាហ្វិក ---
st.divider()
st.header("📊 សរុបចំណូល-ចំណាយ")

if not df.empty:
    # គណនាសរុប $
    usd_income = df[(df["ប្រភេទ"] == "ចំណូល") & (df["រូបិយប័ណ្ណ"] == "$")]["ចំនួនទឹកប្រាក់"].sum()
    usd_expense = df[(df["ប្រភេទ"] == "ចំណាយ") & (df["រូបិយប័ណ្ណ"] == "$")]["ចំនួនទឹកប្រាក់"].sum()
    usd_balance = usd_income - usd_expense

    # គណនាសរុប ៛
    khr_income = df[(df["ប្រភេទ"] == "ចំណូល") & (df["រូបិយប័ណ្ណ"] == "៛")]["ចំនួនទឹកប្រាក់"].sum()
    khr_expense = df[(df["ប្រភេទ"] == "ចំណាយ") & (df["រូបិយប័ណ្ណ"] == "៛")]["ចំនួនទឹកប្រាក់"].sum()
    khr_balance = khr_income - khr_expense

    m1, m2, m3 = st.columns(3)
    m1.metric("ចំណូលសរុប", f"${usd_income:,.2f} | {khr_income:,.0f} ៛")
    m2.metric("ចំណាយសរុប", f"${usd_expense:,.2f} | {khr_expense:,.0f} ៛")
    m3.metric("ប្រាក់ចំណេញសុទ្ធ", f"${usd_balance:,.2f} | {khr_balance:,.0f} ៛")

    # តារាងបង្ហាញទិន្នន័យ (ប្រើ st.table ជំនួស st.dataframe ដើម្បីចៀសវាង Error លើ Python 3.14)
    st.subheader("📋 ប្រវត្តិនៃការកត់ត្រា")
    st.table(df.sort_index(ascending=False))
else:
    st.info("មិនទាន់មានទិន្នន័យនៅឡើយទេ។")