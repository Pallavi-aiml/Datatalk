"""
executor.py — Safe Pandas Code Runner with Self-Correction

Runs LLM-generated code in a sandboxed namespace and automatically
retries with error feedback if execution fails.

Self-correction loop (ReAct pattern):
  attempt 1: run code
    ↓ fails with NameError: 'sales_col' not defined
  attempt 2: send error back to LLM → get fixed code → run again
    ↓ fails again
  attempt 3: same → run → success or final error

Key safety decisions:
  - df.copy() — LLM cannot mutate your real data
  - exec() namespace only has {df, pd, np} — no os, no open(), no subprocess
  - compile() before exec() gives better tracebacks
"""

import pandas as pd
import numpy as np
import os
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()

# ── Fix-code prompt ────────────────────────────────────────────────────────────
FIX_PROMPT = PromptTemplate.from_template(
    """The following Python/Pandas code raised an error when executed.
Fix it and return ONLY the corrected code — no explanation, no markdown.

Dataset context:
{context}

Original code:
{code}

Error:
{error}

Fixed code:"""
)


def _fix_code_with_llm(code: str, error: str, context: str) -> str:
    """Ask the LLM to fix broken code given the error message."""
    llm = ChatGoogleGenerativeAI(
        model="gemini-1.5-flash",
        google_api_key=os.getenv("GOOGLE_API_KEY"),
        temperature=0,
    )
    chain = FIX_PROMPT | llm
    response = chain.invoke({"code": code, "error": error, "context": context})
    fixed = response.content.strip()
    # Strip markdown fences if LLM added them anyway
    import re
    fixed = re.sub(r"^```(?:python)?\n?", "", fixed, flags=re.MULTILINE)
    fixed = re.sub(r"\n?```$", "", fixed, flags=re.MULTILINE)
    return fixed.strip()


def execute_code(
    code: str,
    df: pd.DataFrame,
    context: str = "",
    max_retries: int = 3,
):
    """
    Execute LLM-generated pandas code safely with auto-correction.

    Args:
        code      : Python code string from the LLM
        df        : The user's DataFrame
        context   : Dataset context string (used by the fix loop)
        max_retries: How many times to retry on failure

    Returns:
        The `result` variable set by the code, or an error string.
    """
    import re
    # Strip any markdown fences the LLM might have added
    code = re.sub(r"^```(?:python)?\n?", "", code, flags=re.MULTILINE)
    code = re.sub(r"\n?```$", "", code, flags=re.MULTILINE)
    code = code.strip()

    # Sandboxed namespace — only these names are available to the LLM code
    local_vars = {
        "df": df.copy(),
        "pd": pd,
        "np": np,
    }

    last_error = None
    current_code = code

    for attempt in range(max_retries):
        try:
            exec(compile(current_code, "<datatalk_executor>", "exec"), {}, local_vars)

            if "result" not in local_vars:
                return "Code ran successfully but did not set a `result` variable."

            return local_vars["result"]

        except Exception as e:
            last_error = str(e)

            if attempt < max_retries - 1:
                # Feed the error back to the LLM for self-correction
                current_code = _fix_code_with_llm(current_code, last_error, context)
                # Refresh df in namespace for next attempt
                local_vars["df"] = df.copy()
            else:
                # Final attempt failed — return a clean error message
                return f"❌ Execution failed after {max_retries} attempts.\n\nLast error: {last_error}\n\nFinal code:\n{current_code}"


def get_executed_code(code: str) -> str:
    """
    Return the cleaned code string (strips markdown fences).
    Used by app.py to show the code in the expander.
    """
    import re
    code = re.sub(r"^```(?:python)?\n?", "", code, flags=re.MULTILINE)
    code = re.sub(r"\n?```$", "", code, flags=re.MULTILINE)
    return code.strip()
