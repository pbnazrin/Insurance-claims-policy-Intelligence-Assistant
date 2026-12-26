# Enterprise Insurance Claims & Policy Intelligence Assistant

An AI-powered insurance assistant that combines structured SQL queries, Retrieval-Augmented Generation (RAG), and agentic workflows to answer insurance claim and policy-related questions.

## Overview

Insurance information is often distributed across structured databases and lengthy policy documents. Finding accurate information requires switching between multiple sources.

This project addresses that challenge by providing a unified assistant that can:
- Retrieve claim status and claim details.
- Analyse claim document completeness.
- Answer policy-related questions using policy documents.
- Combine claim information and policy knowledge for contextual analysis.
- Provide source references for policy answers.

## Architecture

```text
                 Streamlit UI
                      |
                  FastAPI
                      |
                  LangGraph
                      |
              Intent Classification
                      |
          +-----------+-----------+
          |           |           |
        SQL         RAG       Combined
          |           |           |
       Claims    ChromaDB     SQL + RAG
       Policies  Hybrid Search
       Documents  Reranking
          |           |
          +-----+-----+
                |
          Ollama LLM
                |
          Final Response
```

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Backend | FastAPI |
| Agent orchestration | LangGraph |
| LLM | Gemma 3 1B via Ollama |
| Embeddings | Sentence Transformers |
| Vector database | ChromaDB |
| Keyword retrieval | TF-IDF |
| Reranking | CrossEncoder |
| Relational database | SQL |
| Language | Python |

## Key Features

### 1. Claim Intelligence
- Retrieve claim status and financial details.
- Identify associated policy information.
- Retrieve claim document records.

### 2. Document Analysis
- Count verified, pending, missing and rejected documents.
- Summarise document completeness.

### 3. Policy Question Answering
- Retrieve relevant policy sections.
- Answer questions about coverage, exclusions and waiting periods.
- Include source references in responses.

### 4. Hybrid RAG
The retrieval pipeline combines:
1. Semantic retrieval using embeddings.
2. Keyword retrieval using TF-IDF.
3. Reciprocal Rank Fusion (RRF).
4. CrossEncoder-based reranking.
5. Context construction and source attribution.
6. LLM-based answer generation.

### 5. Agentic Workflow
LangGraph routes questions to the appropriate SQL, RAG or combined workflow based on detected intent.

## Project Setup

### Prerequisites
- Python 3.10+
- Ollama
- A supported SQL database
- Git

### Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd insurance_genai
```

### Create virtual environment

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Configure environment

Copy `.env.example` to `.env` and configure your local settings.

### Pull the Ollama model

```bash
ollama pull gemma3:1b
```

Make sure Ollama is running locally.

## Running the Application

### Start FastAPI

```bash
py -m uvicorn src.api.main:app --reload
```

### Start Streamlit

Open another terminal:

```bash
py -m streamlit run src/ui/app.py
```

The API will be available at:

`http://127.0.0.1:8000`

The Streamlit interface will display its local URL in the terminal.

## Example Questions

```text
What is the status of claim CLM300500?

Show me the documents associated with claim CLM300500.

What is the waiting period for pre-existing diseases
under Health Secure Plus?

Does Motor Protect Comprehensive cover accidental damage?

Analyse claim CLM300500 and check document completeness.
```

## Future Enhancements

- Improved multi-turn conversational memory.
- More robust follow-up question resolution.
- Retrieval and answer quality evaluation.
- Improved citation and factual consistency validation.
- MCP-based external tool integrations.
- Cloud deployment and production monitoring.

## Disclaimer

This project uses synthetic/training data for educational and demonstration purposes. It is not intended for actual insurance claim adjudication or financial decisions. Policy responses must be verified against the applicable official policy documents.

## Author

Developed as part of a Generative AI and Machine Learning learning project.