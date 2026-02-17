import streamlit as st
import pandas as pd
import os

from document_registry import init_registry
from sync_engine import sync_documents
from vector_store import get_vector_count
from rag_chat import route_query


# ---------------------------------
# PAGE CONFIG
# ---------------------------------
st.set_page_config(page_title="Innsight-AI", layout="wide")

# ---------------------------------
# INIT SYSTEM
# ---------------------------------
init_registry()
os.makedirs("storage/documents", exist_ok=True)

# ---------------------------------
# TOP LEFT CONTROLS
# ---------------------------------
col1, col2 = st.columns([1, 5])

with col1:
    st.write(f"📊 Vector Count: {get_vector_count()}")

    if st.button("🔄 Run Sync"):
        with st.spinner("Syncing documents..."):
            sync_documents()
        st.success("Sync completed")
        st.write(f"📊 Updated Vectors: {get_vector_count()}")

# ---------------------------------
# MAIN TITLE
# ---------------------------------
st.title("Innsight-AI")

# ---------------------------------
# LOAD ACTIVE CSV (if exists)
# ---------------------------------
active_df = None
csv_path = "storage/documents/hotel_data_sample.csv"

if os.path.exists(csv_path):
    try:
        active_df = pd.read_csv(csv_path)
    except Exception:
        active_df = None

# ---------------------------------
# QUERY INPUT
# ---------------------------------
query = st.text_input("Ask your business question:")
submit = st.button("Ask")

# ---------------------------------
# PROCESS QUERY (WITH LOADING)
# ---------------------------------
if submit and query:
    with st.spinner("Thinking..."):
        result = route_query(query, active_df=active_df)

    st.markdown("### Response")
    st.write(result)
