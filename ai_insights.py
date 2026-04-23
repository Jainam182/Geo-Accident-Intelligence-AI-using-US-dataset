import pandas as pd
from groq import Groq
import os
from langchain_community.document_loaders import TextLoader
from langchain_community.embeddings.sentence_transformer import SentenceTransformerEmbeddings
from langchain_community.vectorstores import Chroma
import warnings

# Suppress PyTorch/HuggingFace warnings
warnings.filterwarnings("ignore")

# 🔑 Replace with your API key
GROQ_API_KEY = "Your_API_Key"
client = Groq(api_key=GROQ_API_KEY)

def setup_rag():
    try:
        if not os.path.exists("data/safety_guidelines.txt"):
            return None
        loader = TextLoader("data/safety_guidelines.txt")
        documents = loader.load()
        embedding_function = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")
        db = Chroma.from_documents(documents, embedding_function, persist_directory="./chroma_db")
        return db
    except Exception as e:
        print(f"RAG Setup Error: {e}")
        return None

def generate_ai_report(cluster_stats, filters, filtered_df):
    total_accidents = len(filtered_df)
    avg_risk = round(filtered_df["Dynamic_Risk"].mean(), 3)
    
    # RAG Retrieval
    db = setup_rag()
    rag_context = ""
    if db:
        # Search context based on the current weather or generic severity
        query = f"Safety guidelines for {filters.get('weather_contains', 'high severity')} accidents" if filters else "High severity accidents mitigation strategies"
        docs = db.similarity_search(query, k=1)
        if docs:
            rag_context = docs[0].page_content

    prompt = f"""
You are a senior transportation risk analyst.

Cluster Summary (sorted by avg_risk descending):
{cluster_stats.to_string()}

Reference Urban Planning Guidelines (Use these to justify your strategies):
{rag_context}

INSTRUCTIONS:
- Be analytical, not generic.
- Compare clusters numerically.
- Highlight percentage differences where meaningful.
- Use the Reference Guidelines to propose actionable, cited interventions.

Write:
1. Analytical interpretation of this filtered scenario.
2. Quantitative comparison of the most critical cluster vs others.
3. Priority-ranked intervention strategies based strictly on the provided guidelines.
"""

    print("Generating AI insights with RAG Context...")
    try:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error generating report: {e}"

if __name__ == "__main__":
    pass