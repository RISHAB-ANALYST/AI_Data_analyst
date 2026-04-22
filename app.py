import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime

# Custom CSS
st.set_page_config(page_title="AI Data Insight Generator", layout="wide")

st.markdown("""
<style>
    /* Main title centered and pushed up */
    .main-title {
        text-align: center;
        margin-top: -50px;
        margin-bottom: 30px;
        font-size: 3em;
        background: linear-gradient(90deg, #00F2FF, #BF00FF);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: bold;
    }
    
    /* Schema list styling */
    .schema-list {
        background-color: #1a1a2e;
        padding: 15px;
        border-radius: 8px;
        border-left: 3px solid #00F2FF;
    }
    
    .schema-header {
        color: #00F2FF;
        font-weight: bold;
        margin-bottom: 15px;
        font-size: 1em;
    }
    
    .schema-item {
        margin-bottom: 12px;
        padding: 10px;
        background-color: #2a2a3e;
        border-radius: 5px;
        color: #00F2FF;
    }
    
    .schema-item-name {
        font-size: 1em;
        font-weight: bold;
        margin-bottom: 8px;
    }
    
    /* Chat area */
    .chat-area {
        background-color: #0f0f1e;
        border: 1px solid #00F2FF;
        border-radius: 8px;
        padding: 15px;
        min-height: 400px;
        max-height: 500px;
        overflow-y: auto;
        margin-bottom: 15px;
    }
    
    .input-area {
        background-color: #1a1a2e;
        border: 1px solid #00F2FF;
        border-radius: 8px;
        padding: 15px;
    }
</style>
""", unsafe_allow_html=True)

# Centered title
st.markdown('<div class="main-title">AI Data Insight Generator</div>', unsafe_allow_html=True)

file = st.file_uploader("Upload CSV or Excel file")

if file is None:
    st.info("Upload a '.csv', '.xlsx', '.xls', '.tsv', '.parquet' file to get started")
else:
    allowed_extensions = ['.csv', '.xlsx', '.xls', '.tsv', '.parquet']
    file_extension = file.name.split('.')[-1].lower()
    
    if f'.{file_extension}' not in allowed_extensions:
        st.error(f"Invalid file type: .{file_extension}")
        st.info(f"Supported formats: {', '.join(allowed_extensions)}")
    else:
        from data_processing import load_file, infer_all_types, apply_types
        
        df = load_file(file, file_extension)
        inferred_types = infer_all_types(df)
        df = apply_types(df, inferred_types)
        
        # Data Preview
        st.subheader("Data Preview")
        st.write(df.head(5))
        
        st.success("Data cleaned and types inferred")
        
        # Data Summary (Full width)
        st.subheader("Data Summary")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Rows", len(df))
        with col2:
            st.metric("Total Columns", len(df.columns))
        with col3:
            numeric_cols = df.select_dtypes(include=['number']).columns
            st.metric("Numeric Fields", len(numeric_cols))
        with col4:
            date_cols = df.select_dtypes(include=['datetime']).columns
            st.metric("Date Fields", len(date_cols))
        
        # Schema & Table Layout
        left_col, right_col = st.columns([1.2, 1.8])
        
        # LEFT: Schema List with Dropdowns
        with left_col:
            st.markdown('<div class="schema-header">📋 Schema Management</div>', unsafe_allow_html=True)
            
            with st.form("type_override_form"):
                updated_types = {}
                
                for col in df.columns:
                    inferred = inferred_types[col]
                    
                    st.markdown(f'<div class="schema-item"><div class="schema-item-name">{col}</div></div>', unsafe_allow_html=True)
                    
                    updated_types[col] = st.selectbox(
                        f"Type for {col}",
                        options=['int', 'float', 'string', 'datetime', 'boolean'],
                        index=['int', 'float', 'string', 'datetime', 'boolean'].index(inferred),
                        key=f"dtype_{col}",
                        label_visibility="collapsed"
                    )
                
                if st.form_submit_button(" Apply Types", use_container_width=True):
                    for col, new_dtype in updated_types.items():
                        if new_dtype == 'datetime':
                            df[col] = pd.to_datetime(df[col], errors='coerce')
                        elif new_dtype == 'int':
                            df[col] = pd.to_numeric(df[col], errors='coerce').round().astype('Int64', errors='ignore')
                        elif new_dtype == 'float':
                            df[col] = pd.to_numeric(df[col], errors='coerce')
                        elif new_dtype == 'boolean':
                            df[col] = df[col].astype(bool, errors='ignore')
                        else:
                            df[col] = df[col].astype(str)
                        inferred_types[col] = new_dtype
                    st.success("✅ Types updated!")
        
        # RIGHT: Current Schema Table
        with right_col:
            st.markdown('<div class="schema-header">📊 Current Schema</div>', unsafe_allow_html=True)
            
            schema_data = pd.DataFrame({
                "Field": df.columns,
                "Type": [inferred_types[col] for col in df.columns],
                "Non-Null": [df[col].notna().sum() for col in df.columns],
                "Sample": [str(df[col].dropna().iloc[0])[:25] if df[col].notna().sum() > 0 else "N/A" for col in df.columns]
            })
            st.dataframe(schema_data, use_container_width=True, hide_index=True)
        
        # Chat Interface (Full width below)
        st.markdown("---")
        
        st.markdown('<div style="color: #00F2FF; font-weight: bold; font-size: 1.2em; margin-bottom: 15px;"></div>', unsafe_allow_html=True)
        
        # Input area
        from calling_Ollama import ask_question
        ask_question(df, inferred_types)