# 🚨 Geo Accident Intelligence AI

A production-grade, **AI-powered geospatial analytics and routing system** designed to identify traffic accident hotspots, dynamically model risk, and generate actionable urban planning insights. It combines **Machine Learning (Random Forest)**, **Retrieval-Augmented Generation (RAG)**, **Live API Ingestion**, and **3D Geospatial Visualization** into a single Streamlit application.

---

## Dataset

This project utilizes the **US Accidents Dataset** (covering 49 states). Due to file size constraints, the CSV is not included in the repository. 
You can download the dataset here: [US Accidents (2016 - 2023) - Kaggle](https://www.kaggle.com/datasets/sobhanmoosavi/us-accidents)

---

## Capstone Framing

This project represents an advanced geospatial AI pipeline, going beyond simple data visualization. It incorporates predictive machine learning, real-time environmental data, vector database retrieval, and dynamic graph routing. Each architectural decision—from ML caching to RAG-grounded LLM insights—addresses real-world challenges in urban safety and traffic management.

### Problem Statement

City planners and navigation users face two opposing challenges:
1. **Static Analysis vs Real-Time Risk**: Accident data is often static, but risk is highly dependent on live factors like weather and time of day.
2. **Generic AI vs Domain-Specific Advice**: Standard LLMs provide generic urban planning advice rather than citing specific, localized safety guidelines based on environmental conditions.

This project solves this by using a **dynamic ML risk model** updated by **live weather APIs**, combined with a **RAG pipeline** that grounds LLM reports strictly in documented safety policies.

### Core Features & Use Cases

| Feature | Description | Guardrails / Tech Stack |
|---|---|---|
| **Predictive Risk Modeling** | Predicts accident severity dynamically. | Scikit-Learn `RandomForestRegressor` |
| **"What-If" Policy Simulation** | UI sliders to simulate visibility/temp changes. | Recalculates risk and triggers PyDeck re-render |
| **Live Data Ingestion** | Fetches real-time weather for top hotspots. | Open-Meteo REST API |
| **Safe-Route Engine** | Calculates routes bypassing high-risk clusters. | OSRM API + PyDeck PathLayer & ScatterplotLayer |
| **RAG AI Insights** | Generates cited mitigation strategies. | Groq LLM + ChromaDB + LangChain |

### Technical Complexity

| Dimension | What's hard | How it's solved |
|---|---|---|
| **Geospatial Rendering** | Rendering thousands of points smoothly. | Replaced Folium with GPU-accelerated **PyDeck (3D Hexbins)**. |
| **Dynamic ML on the Fly** | Training models repeatedly is slow. | `@st.cache_resource` for Random Forest training; rapid inference. |
| **Hallucination in Reports** | LLMs invent generic traffic advice. | **ChromaDB RAG** pipeline injects explicit policy guidelines into the prompt. |
| **Visualizing Routes** | Drawing dynamic API routes on a 3D map. | Merging OSRM Polyline decoding with PyDeck `PathLayer` and distinct Start/End markers. |

---

## System Architecture

### High Level Pipeline

```mermaid
flowchart TD
    User([User / City Planner])
    UI[Streamlit App<br/>app.py]
    
    subgraph Data Layer
        CSV[(Accidents CSV)]
        KB[(Safety Guidelines<br/>txt)]
        VDB[(ChromaDB)]
    end
    
    subgraph Processing Engine
        ML[Random Forest<br/>Risk Model]
        KMeans[MiniBatchKMeans<br/>Clustering]
        NL[NL to JSON Filter<br/>Groq LLM]
    end
    
    subgraph External APIs
        Weather[Open-Meteo API<br/>Live Data]
        OSRM[OSRM Routing API<br/>Safe Routes]
        Groq[Groq LLM<br/>AI Insights]
    end
    
    User <--> UI
    UI --> NL
    UI --> ML
    UI --> Weather
    UI --> OSRM
    
    CSV --> ML
    ML --> KMeans
    KMeans --> UI
    
    KB --> VDB
    VDB --> Groq
    Groq --> UI
```

### Safe-Route & Simulation Workflow

```mermaid
flowchart LR
    A[Adjust Simulation Sliders] --> B[Recalculate Dynamic Risk]
    B --> C[Re-Cluster Hotspots]
    C --> D[Update 3D PyDeck Map]
    
    E[Select Start/End Clusters] --> F[Fetch OSRM Route]
    F --> G[Decode Polyline]
    G --> H[Render Path & Markers]
    D --> H
```

### RAG Insights Workflow

```mermaid
flowchart TD
    A[Click 'Generate AI Report'] --> B[Extract Active Filters & Top Cluster]
    B --> C[Query ChromaDB for relevant policies]
    C --> D[Inject Context + Cluster Stats into Prompt]
    D --> E[Groq LLM Generates Report]
    E --> F[Render Markdown in UI]
```

---

## How to Run

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Run the Application:**
   ```bash
   streamlit run app.py
   ```

*Note: Ensure you have a valid Groq API key configured in the scripts.*
