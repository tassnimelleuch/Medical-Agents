# Medical Agent

A multi-agent medical chatbot system that combines RAG (Retrieval Augmented Generation) with CrewAI orchestration to provide intelligent medical information and clinical recommendations.

## Features

- **Medical RAG System**: Retrieves medical data from Neo4j graph database to answer clinical queries with accurate context
- **CrewAI Orchestration**: Multi-agent framework for coordinating specialized medical tasks
- **Dual Chatbot Architecture**:
  - **Data Chatbot**: Queries medical knowledge base for information
  - **Clinical Advisor**: Provides expert medical recommendations and clinical guidance
- **Groq LLM Integration**: Fast and efficient language model for medical text generation
- **Neo4j Graph Database**: Structured medical knowledge graph for enhanced data retrieval
- **Streamlit Interface**: Interactive web interface for easy interaction

## Project Structure

```
Medical_Agent/
├── medical_chatbot/
│   ├── app.py              # Streamlit application entry point
│   ├── interface.py        # User interface components
│   ├── crew_orchestrator.py # CrewAI agents coordination
│   ├── medical_rag.py      # RAG system implementation
│   ├── neo4j_connector.py  # Database connection & queries
│   ├── groq_llm.py         # Groq LLM wrapper
│   ├── config.py           # Configuration & API keys
│   └── utils.py            # Utility functions
├── data/
│   └── script.py           # Data processing scripts
├── import_neo4j.py         # Neo4j data import utilities
└── README.md
```



## Usage

Start the application:
```bash
streamlit run medical_chatbot/app.py
```

The chatbot will:
1. Query your Neo4j medical knowledge base
2. Provide clinical recommendations using Groq LLM
3. Display coordinated responses through CrewAI agents

## Key Components

- **MedicalRAGChatbot**: Core RAG system for medical queries
- **MedicalCrewOrchestrator**: Coordinates multiple specialized agents
- **Neo4jConnector**: Manages database connections and Cypher queries
- **GroqLLM**: Wrapper for Groq language model API

## Notes

- Requires Neo4j database with medical data loaded
- Uses Groq API for LLM inference (requires valid API key)
