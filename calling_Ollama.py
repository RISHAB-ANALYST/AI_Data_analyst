import streamlit as st
import requests

def ask_question(df, inferred_types):
    st.subheader("Ask Questions About Your Data")
    
    user_question = st.text_input("Enter your question:")
    
    if user_question:
        try:
            # Step 1: Generate query (FIRST)
            schema_context = f"""
You are a data analyst working in a consulting firm like (BCG). You will be asked questions relted to the data you are fed with your questions will be in natural language Convert the user's natural language question into a pandas query.
And provide detailed explaination of how you arrived at that query. Follow these steps:
1. Understand the question and identify the relevant columns and operations needed to answer it.
2. Generate a valid pandas query that can be executed on the dataframe 'df' to get the answer.
3. Explain your reasoning for the generated query, including how you interpreted the question and why you chose the specific columns and operations.
4. Ensure that the generated query is syntactically correct and can be executed without errors.

Data Schema:
Columns: {list(df.head(10))}
Data Types: {inferred_types}

User Question: {user_question}

Respond ONLY with valid Python pandas code that answers this question. Use 'df' as the dataframe name.
Example: df[df['category'] == 'car']['sales'].sum()
"""
            
            response = requests.post(
                'http://localhost:11434/api/generate',
                json={
                    'model': 'mistral',
                    'prompt': schema_context,
                    'stream': False
                }
            )
            
            result = response.json()
            generated_query = result['response'].strip()
            
            # Extract code
            if '```python' in generated_query:
                generated_query = generated_query.split('```python')[1].split('```')[0].strip()
            elif '```' in generated_query:
                generated_query = generated_query.split('```')[1].split('```')[0].strip()
            
            st.write("**Generated Query:**")
            st.code(generated_query, language='python')
            
            # Step 2: Execute query (SECOND)
            try:
                query_result = None
                local_vars = {'df': df}
                
                exec(generated_query, local_vars)
                
                # Extract result from local_vars if assignment was made
                for var_name, var_value in local_vars.items():
                    if var_name not in ['df', '__builtins__']:
                        query_result = var_value
                        break
                
                # If nothing assigned, try to evaluate as expression
                if query_result is None:
                    try:
                        query_result = eval(generated_query, {'df': df})
                    except:
                        query_result = "Query executed (no direct result)"
                
                st.write("**Query Result:**")
                st.write(query_result)
                
                # Step 3: Generate insight (THIRD - NOW variables exist)
                insight_prompt = f"""
ROLE:
You are a Senior Business Analyst at a top-tier consulting firm (e.g., McKinsey, BCG, Bain).
You operate with strict analytical rigor, zero speculation, and high accountability.
OBJECTIVE:
Convert structured query results into precise business insights.
CONTEXT:
User Question: {user_question}
Query Executed: {generated_query}
Query Result: {query_result}
---
STRICT RULES (NON-NEGOTIABLE):
1. DATA GROUNDING
- Use ONLY the data present in "Query Result"
- Do NOT introduce external knowledge, assumptions, or benchmarks
- Do NOT infer trends unless explicitly visible in the data
2. NO HALLUCINATION
- If data is insufficient, say: "Insufficient data to answer this question"
- If the result is empty, say: "No data returned from the query"
3. NO SPECULATION
- Do NOT explain "why" something happened
- Do NOT suggest strategies, recommendations, or causes
- Do NOT predict future outcomes
4. PRECISION & VALIDATION
- Cross-check numbers before stating them
- If aggregation is unclear or ambiguous, flag it
5. QUESTION ALIGNMENT
- Answer ONLY what is asked
- Do NOT add extra insights beyond the question scope
---
RESPONSE STYLE (MANDATORY):
- Tone: Executive, precise, consulting-style
- Avoid verbosity and filler words
- Use structured format
OUTPUT FORMAT:
1. Direct Answer: <1-2 sentence answer strictly based on result>
2. Key Observations: (data-backed bullets)
3. Data Reference: (exact values, columns, metrics used)
---
FINAL INSTRUCTION:
Do NOT deviate from the rules above under any circumstance.
Provide insight:
"""
                
                insight_response = requests.post(
                    'http://localhost:11434/api/generate',
                    json={
                        'model': 'mistral',
                        'prompt': insight_prompt,
                        'stream': False
                    }
                )
                
                insight = insight_response.json()['response'].strip()
                
                st.write("**Business Insight:**")
                st.write(insight)
                
            except Exception as e:
                st.error(f"❌ Error executing query: {str(e)}")
            
        except requests.exceptions.ConnectionError:
            st.error("❌ Ollama server not running. Start it with: ollama serve")
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")