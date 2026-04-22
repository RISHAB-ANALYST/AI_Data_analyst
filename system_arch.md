# System Architecture

## Data Flow
User Upload (CSV/Excel)
↓
Load & Parse File
↓
Infer Data Types (first 10 rows)
↓
Apply Type Conversions
↓
Display Preview & Schema
↓
User Question (Natural Language)
↓
Send to Ollama LLM
↓
LLM Generates Pandas Query
↓
Execute Query on DataFrame
↓
Get Result
↓
Send Result + Question to LLM (with strict rules)
↓
LLM Formats as Business Insight
↓
Display Answer
