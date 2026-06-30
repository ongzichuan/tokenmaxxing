from langchain_core.tools import tool


@tool
def calculator(expression: str) -> str:
    """
    Evaluate a basic mathematical expression.
    Example input: 1234 * 5678
    """

    try:
        allowed_chars = "0123456789+-*/(). "

        cleaned = ""

        for char in expression:
            if char in allowed_chars:
                cleaned += char

        if not cleaned.strip():
            return "No valid mathematical expression found."

        result = eval(cleaned)

        return str(result)

    except Exception as e:
        return f"Calculator error: {str(e)}"