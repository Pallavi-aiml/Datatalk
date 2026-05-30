# 🗂️ DataTalk — Chat with Your CSV

> Upload any CSV → Ask questions in plain English → Get instant answers, tables, and charts.
> No SQL. No code. Just ask.

---

## 🎥 Demo

| Ask a question | Get answer + chart |
|---|---|
| "What is the total revenue per category?" | Bar chart + table |
| "Who are the top 5 customers by spending?" | Ranked table |
| "Show all returned orders" | Filtered DataFrame |
| "What percentage of orders were returned?" | Scalar result |

---

## 🧠 How It Works

```
User Question
     │
     ▼
┌─────────────────────────────────────┐
│  profiler.py                        │
│  Extract schema — dtypes, nulls,    │
│  sample values, min/max/mean        │
└─────────────┬───────────────────────┘
              │
              ▼
┌─────────────────────────────────────┐
│  context_builder.py                 │
│  Build LLM context string from      │
│  schema + sample rows               │
└─────────────┬───────────────────────┘
              │
              ▼
┌─────────────────────────────────────┐
│  chain.py                           │
│  LangChain PromptTemplate           │
│  + Groq LLaMA 3.3 70b              │
│  → generates Pandas code            │
└─────────────┬───────────────────────┘
              │
              ▼
┌─────────────────────────────────────┐
│  executor.py                        │
│  Safe exec() in sandboxed namespace │
│  Auto-retry with error feedback     │
│  (up to 3 attempts)                 │
└─────────────┬───────────────────────┘
              │
              ▼
┌─────────────────────────────────────┐
│  utils.py                           │
│  Auto-chart detection               │
│  CSV download button                │
│  Dataset summary                    │
└─────────────┬───────────────────────┘
              │
              ▼
         Answer + Chart + Code
```

---

## ✨ Features

- **Natural Language to Pandas** — LLM writes executable Python/Pandas code internally
- **Self-Correction Loop** — if generated code fails, the error is fed back to the LLM to fix it (up to 3 retries)
- **Schema-Aware Prompting** — column names, dtypes, sample values, and stats are injected into every prompt so the LLM never hallucinates column names
- **Auto Chart Generation** — automatically detects if result is plottable and renders bar/line/scatter charts
- **Code Transparency** — every answer shows the Pandas code that was generated
- **CSV Download** — export any result table as a CSV file
- **Chat History** — remembers previous questions for follow-up context
- **Works with any CSV** — sales data, survey results, logs, financial data, anything

---

## 🏗️ Project Structure

```
datatalk/
├── app.py                # Streamlit UI — wires all modules together
├── profiler.py           # CSV schema extraction (dtypes, nulls, stats)
├── context_builder.py    # Converts schema into LLM-readable context string
├── chain.py              # LangChain PromptTemplate + Groq LLM
├── executor.py           # Safe exec() with self-correction retry loop
├── utils.py              # Auto-chart, download button, dataset summary
├── requirements.txt      # Python dependencies
├── sample_data.csv       # Sample e-commerce dataset to try
├── .env                  # API keys (not committed)
└── README.md
```

---

## 🔧 Tech Stack

| Layer | Technology |
|---|---|
| UI | Streamlit |
| LLM Orchestration | LangChain |
| LLM Model | Groq — LLaMA 3.3 70b Versatile |
| Data Engine | Pandas + NumPy |
| Code Execution | Python exec() sandboxed namespace |
| Config | python-dotenv |

---

## 🚀 Setup & Run

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/datatalk.git
cd datatalk
```

### 2. Create virtual environment
```bash
python -m venv venv

# Mac/Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Get your free Groq API key
- Go to [console.groq.com](https://console.groq.com)
- Sign up with Google (free, no credit card)
- Create an API key

### 5. Create `.env` file
```
GROQ_API_KEY=gsk_your_key_here
```

### 6. Run the app
```bash
streamlit run app.py
```

Visit `http://localhost:8501`

---

## 💬 Sample Questions to Try

**Exploration**
```
Show me the first 5 rows
What are all the column names and data types?
Are there any missing values?
```

**Aggregations**
```
What is the total revenue per category?
Which product has the highest total sales?
What is the average order value per region?
```

**Filtering**
```
Show all orders that were Returned
Show Electronics orders only
Which orders have quantity greater than 2?
```

**Rankings**
```
Who are the top 5 customers by total spending?
Which region placed the most orders?
What are the 3 most expensive products?
```

**Trends**
```
Show total revenue by month
How many orders were placed each month?
```

**Stats**
```
What percentage of orders were returned?
What is the min, max and average unit price?
How many unique customers are there?
```

---

## 🔬 Architecture Deep Dive

### Why This Is "Mini RAG"

Classical RAG chunks documents → embeds them → retrieves via vector search.

DataTalk does the same conceptually but for structured data:

| Classical RAG | DataTalk |
|---|---|
| Document chunks | DataFrame rows/columns |
| Embedding + vector store | Schema extraction |
| Semantic retrieval | LLM writes precise Pandas query |
| LLM answers from chunks | LLM explains query result |

Instead of fuzzy vector retrieval, code execution gives **exact, reproducible answers**.

### Self-Correction (ReAct Pattern)
```python
for attempt in range(max_retries):
    try:
        exec(code, sandboxed_namespace)
        return result
    except Exception as e:
        code = fix_code_with_llm(code, error)  # LLM sees its own mistake
```

### Sandboxed Execution
```python
namespace = {
    "df": df.copy(),   # copy protects original data
    "pd": pandas,
    "np": numpy,
    # nothing else — no os, no open(), no subprocess
}
```

---

## 🎤 Interview Talking Points

- *"I built a Text-to-Pandas system — the LLM generates executable Python code, not just text answers"*
- *"I implemented a self-correction loop — if generated code throws an error, the error is fed back to the LLM to fix it"*
- *"I used schema-aware prompting — the LLM is given column names, data types, and sample rows so it never hallucinates column names"*
- *"The execution is sandboxed — the LLM only has access to df, pandas, and numpy — it cannot run system commands"*
- *"This is a Mini-RAG pattern — instead of vector retrieval, I use code execution for exact, reproducible answers"*

---

## 📄 License

MIT License — free to use, modify, and distribute.
