from unicodedata import numeric

import pandas as pd

def infer_dtype(col_data, col_name):
    sample = col_data.dropna().head(10).tolist()
    
    if len(sample) == 0:
        return 'string'
    
    datetime_count = 0
    for val in sample:
        try:
            pd.to_datetime(val)
            datetime_count += 1
        except:
            pass
    if datetime_count / len(sample) >= 0.8:
        return 'datetime'
    
    bool_vals = {'true', 'false', '0', '1', 'yes', 'no', 'y', 'n'}
    bool_count = sum(1 for val in sample if str(val).lower() in bool_vals)
    if bool_count / len(sample) >= 0.8:
        return 'boolean'
    
    numeric_count = 0
    has_decimal = 0
    for val in sample:
        try:
            float(val)
            numeric_count += 1
            if '.' in str(val):
                has_decimal += 1
        except:
            pass
    if numeric_count / len(sample) >= 0.8:
        return 'float' if has_decimal > 0 else 'int'
    
    return 'string'

def load_file(file, file_extension):
    if file_extension == 'csv':
        return pd.read_csv(file, dtype=str)
    elif file_extension == 'tsv':
        return pd.read_csv(file, sep='\t', dtype=str)
    elif file_extension == 'parquet':
        return pd.read_parquet(file)
    else:
        return pd.read_excel(file, dtype=str)

def infer_all_types(df):
    inferred_types = {}
    for col in df.columns:
        inferred_types[col] = infer_dtype(df[col], col)
    return inferred_types

def apply_types(df, inferred_types):
    for col, dtype in inferred_types.items():
        try:
            if dtype == 'datetime':
                df[col] = pd.to_datetime(df[col], errors='coerce')
            elif dtype == 'int':
                numeric = pd.to_numeric(df[col], errors='coerce')
                df[col] = numeric.fillna(0).round().astype('int64')
            elif dtype == 'float':
                df[col] = pd.to_numeric(df[col], errors='coerce')
            elif dtype == 'boolean':
                df[col] = df[col].astype(str).str.lower().map({'true': True, 'false': False, '1': True, '0': False, 'yes': True, 'no': False})
            else:
                df[col] = df[col].astype(str)
        except Exception as e:
            df[col] = df[col].astype(str)
    return df