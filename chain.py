import os
from langchain_core.prompts import PromptTemplate
from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

CODE_GEN_PROMPT = PromptTemplate.from_template(
    """{context}

The dataframe is already loaded as `df`. Do NOT read any file.
User question: {question}

Write ONLY executable Python/Pandas code to answer this question.
- No explanation.
- No markdown fences.
- No print() calls.
- Store the final answer in a variable called `result`.
- Only use pandas (pd) and numpy (np).
"""
)

def build_chain(context: str):
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        api_key=os.getenv("GROQ_API_KEY"),
        temperature=0,
        max_tokens=1024,
    )
    chain = CODE_GEN_PROMPT | llm
    return chain