
# AI-Powered Business Intelligence & Decision Intelligence Platform

An end-to-end Business Intelligence platform combining data analytics, machine learning, Retrieval-Augmented Generation (RAG), and multi-agent AI to support data-driven business decisions.

## Project Overview

This project provides an integrated platform for analyzing sales data, forecasting future revenue, exploring business documents using AI, and generating data-driven recommendations.

It combines traditional Business Intelligence techniques with modern AI technologies through an interactive Streamlit dashboard.

## Key Features

### 1. Business Intelligence Dashboard
- Interactive sales performance dashboard.
- Total revenue, quantity sold, order count, and product KPIs.
- Revenue analysis by product and region.
- Cleaned sales data visualization.
- Business performance highlights.

### 2. AI-Powered Sales Forecasting
- Random Forest Regression for revenue forecasting.
- Daily sales feature engineering.
- Lag-based features and rolling averages.
- Recursive 30-day revenue forecasting.
- Model evaluation using MAE and RMSE.
- Comparison against a seasonal-naive baseline.

### 3. AI Document Chatbot (RAG Application)
- Upload business PDF documents.
- Extract text using PyMuPDF.
- Split documents into smaller text chunks.
- Generate embeddings using Sentence Transformers.
- Retrieve relevant information using FAISS.
- Generate contextual answers using Ollama and Llama 3.2.
- Display retrieved source page references.
- Avoid inventing answers when information is unavailable in the retrieved context.

### 4. AI Multi-Agent Business Assistant

The platform includes five specialized agents:

| Agent | Responsibility |
|---|---|
| Data Analyst Agent | Analyzes sales data and identifies business insights. |
| Prediction Agent | Summarizes future sales forecasts. |
| Recommendation Agent | Generates data-driven business recommendations. |
| SQL Agent | Generates, validates, and executes SQL queries. |
| Supervisor Agent | Routes questions to the appropriate agent. |

Users can ask business questions in natural language, and the Supervisor Agent selects the appropriate workflow.

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Data Analysis | Pandas, NumPy |
| Data Visualization | Plotly |
| Dashboard | Streamlit |
| Database | Microsoft SQL Server |
| Database Connectivity | PyODBC, SQLAlchemy |
| Machine Learning | Scikit-learn, Random Forest |
| PDF Processing | PyMuPDF |
| Embeddings | Sentence Transformers |
| Vector Database | FAISS |
| Large Language Model | Llama 3.2 (3B) |
| Local LLM Runtime | Ollama |
| Version Control | Git, GitHub |

## System Architecture

```text
                 Business User
                       |
                       v
              Streamlit Dashboard
                       |
          +------------+------------+
          |            |            |
          v            v            v
     BI Analytics   Forecasting   AI Document
          |            |          Chatbot (RAG)
          v            v            |
      SQL Server   Random Forest    v
          |         Model        PyMuPDF
          |                         |
          |                    Text Chunking
          |                         |
          |                    Embeddings
          |                         |
          |                       FAISS
          |                         |
          |                    Ollama LLM
          |                         |
          +-------------+-----------+
                        |
                        v
              Multi-Agent Assistant
                        |
                  Supervisor Agent
                        |
        +---------------+---------------+
        |               |               |
        v               v               v
   Data Analyst     Prediction     Recommendation
      Agent           Agent           Agent
        |
        v
     SQL Agent
        |
        v
    SQL Server
```

## Project Structure

```text
AI_Business_Intelligence/
│
├── agents/
│   ├── data_analyst.py
│   ├── prediction_agent.py
│   ├── recommendation_agent.py
│   ├── sql_agent.py
│   ├── supervisor.py
│   ├── test_data_analyst.py
│   ├── test_prediction_agent.py
│   ├── test_recommendation_agent.py
│   ├── test_sql_agent.py
│   └── test_supervisor.py
│
├── analytics/
│   └── sql_analytics.py
│
├── data/
│   ├── raw/
│   │   ├── sales_data.csv
│   │   └── sample_business_report.pdf
│   │
│   └── processed/
│       ├── daily_sales.csv
│       ├── sales_forecast.csv
│       └── forecast_evaluation.csv
│
├── src/
│   ├── app.py
│   ├── database.py
│   ├── forecasting.py
│   ├── load_sales_data.py
│   ├── document_processor.py
│   ├── embedding_generator.py
│   ├── vector_store.py
│   ├── rag_chatbot.py
│   ├── rag_pipeline.py
│   └── rag_ui.py
│
├── tests/
├── models/
├── reports/
├── utils/
│
├── requirements.txt
├── README.md
└── .gitignore
```

## Dataset

The project uses a synthetic sales dataset created for demonstration and testing purposes.

Dataset characteristics:

- 3,581 sales records.
- Four products: Laptop, Mobile, Tablet, and Headphones.
- Four regions: North, South, East, and West.
- Daily sales data covering January–December 2025.
- Revenue, quantity, order, product, region, and customer information.

**Note:** The dataset is simulated and does not represent actual company transactions.

## Model Evaluation

The Random Forest forecasting model was evaluated against a seasonal-naive baseline using a historical holdout period.

| Metric | Random Forest | Baseline |
|---|---:|---:|
| MAE | 353,353.93 | 685,213.36 |
| RMSE | 410,300.31 | 753,047.88 |

The Random Forest model achieved approximately **48.43% lower MAE** than the baseline on the evaluation period.

These results represent one historical evaluation and do not guarantee future forecasting performance.

## Installation and Setup

### Prerequisites

- Python 3.13 (64-bit)
- Microsoft SQL Server
- SQL Server ODBC Driver
- Ollama
- Git
- Visual Studio Code

### Step 1: Clone the Repository

```bash
git clone https://github.com/Lakshana-IK/AI_Business_Intelligence.git
cd AI_Business_Intelligence
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure SQL Server

Update the SQL Server connection details in:

```text
src/database.py
```

Configure the server instance, database name, and ODBC driver according to your local environment.

Create the database:

```sql
CREATE DATABASE AI_Business_Intelligence_DB;
```

### Step 5: Load the Sales Dataset

```bash
python -m src.load_sales_data
```

This loads the demonstration sales dataset into SQL Server.

### Step 6: Install and Run Ollama

Install Ollama and download the model:

```bash
ollama pull llama3.2:3b
```

Ensure Ollama is running before using the AI features.

### Step 7: Launch the Dashboard

```bash
python -m streamlit run src/app.py
```

Open the local Streamlit URL displayed in your terminal.

## Running Agent Tests

Run individual agent tests using:

```bash
python -m agents.test_data_analyst
python -m agents.test_prediction_agent
python -m agents.test_recommendation_agent
python -m agents.test_sql_agent
python -m agents.test_supervisor
```

## Project Testing Status

The core application and its main workflows have been tested:

- SQL Server integration.
- Interactive Streamlit dashboard.
- Random Forest forecasting and evaluation.
- PDF upload and RAG question answering.
- Five-agent business assistant.
- Supervisor-based agent routing.
- SQL query generation and execution.

## Limitations

- Sales data is synthetic and intended for demonstration.
- Forecasts are estimates and may not reflect actual future sales.
- The RAG chatbot has been tested using a sample fictional PDF; performance on other document types may vary.
- AI-generated responses may require verification.
- The SQL validation logic is a project-level safeguard and is not a substitute for production-grade database security.

## Future Enhancements

- Integrate real-time business datasets.
- Add more advanced forecasting models.
- Improve RAG retrieval and document citation capabilities.
- Introduce additional specialized AI agents.
- Add role-based authentication and access control.
- Deploy the application to a cloud platform.

## Author

**Lakshana I.K.**

Data Analytics | Business Intelligence | Python | SQL | Machine Learning | Generative AI

- GitHub: https://github.com/Lakshana-IK
- LinkedIn: https://linkedin.com/in/lakshana23/
