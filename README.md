# AI Data Insight Generator

An on-premises data analysis tool that converts natural language questions into pandas queries using local LLM (Ollama).

## Features
- Upload CSV/Excel files
- Intelligent data type inference
- Manual type override
- Natural language → Pandas query conversion
- Business insight generation with Ollama

## Setup

### Prerequisites
- Python 3.8+
- Ollama (https://ollama.ai)

### Installation
```bash
git clone <your-repo-url>
cd AI_Data_analyst
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux
pip install -r requirements.txt
```

### Run Ollama
```bash
ollama serve
# In another terminal
ollama pull mistral
```

### Run App
```bash
streamlit run app.py
```
