import ollama

from business_formulas import run_formula
from analytics_engine import run_analytics
from vector_store import query_vector_store


# ---------------------------------
# Safe LLM Wrapper
# ---------------------------------

def ask_llm(prompt):
    try:
        response = ollama.chat(
            model="tinyllama",
            messages=[{"role": "user", "content": prompt}],
            options={"num_predict": 200}  # limit token generation
        )

        content = response["message"]["content"]

        if not content or content.strip() == "":
            return "LLM returned empty response."

        return content.strip()

    except Exception as e:
        return f"LLM Error: {str(e)}"



# ---------------------------------
# Hybrid Router
# ---------------------------------

def route_query(query, active_df=None):

    # 1️⃣ Formula Layer
    if active_df is not None:
        formula_result = run_formula(query, active_df)
        if formula_result:
            return formula_result

    # 2️⃣ Analytics Layer
    if active_df is not None:
        analytics_result = run_analytics(query, active_df)
        if analytics_result:
            return analytics_result

    # 3️⃣ Vector RAG Layer
    docs = query_vector_store(query)

    if docs and len(docs) > 0:
        context = docs[0] # limit context for tiny models

        prompt = f"""
You are an information extraction system.

Answer strictly using ONLY the context below.
If the answer is not clearly found,
reply exactly with:
NOT FOUND

Context:
{context}

Question:
{query}

Answer:
"""
        return ask_llm(prompt)

    # 4️⃣ Fallback LLM
    fallback_prompt = f"""
You are Innsight-AI.

Answer clearly and concisely.

Question:
{query}
"""
    return ask_llm(fallback_prompt)
