import os
from typing import TypedDict, List, Dict, Any

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langgraph.graph import StateGraph, END

from app.tools.calculator import calculator

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


class AgentState(TypedDict):
    messages: List[Any]
    final_answer: str


def load_soul():
    try:
        with open("app/soul.md", "r", encoding="utf-8") as file:
            return file.read()
    except Exception:
        return "You are TokenMaxxing, an Agentic AI assistant. Answer clearly and practically."


llm = ChatOpenAI(
    model="gpt-4o-mini",
    api_key=OPENAI_API_KEY,
    temperature=0.3
)


def calculator_detector(user_input: str) -> bool:
    keywords = [
        "calculate",
        "what is",
        "multiply",
        "plus",
        "minus",
        "divide",
        "*",
        "+",
        "-",
        "/"
    ]

    return any(keyword in user_input.lower() for keyword in keywords)


def extract_math_expression(user_input: str) -> str:
    allowed_chars = "0123456789+-*/(). "

    expression = ""

    for char in user_input:
        if char in allowed_chars:
            expression += char

    return expression.strip()


def agent_node(state: AgentState) -> AgentState:
    messages = state["messages"]

    latest_user_message = ""

    for message in reversed(messages):
        if isinstance(message, HumanMessage):
            latest_user_message = message.content
            break

    if calculator_detector(latest_user_message):
        expression = extract_math_expression(latest_user_message)

        if expression:
            try:
                tool_result = calculator.invoke(expression)

                tool_context = f"""
The user asked a calculation question.

Calculation expression:
{expression}

Calculator result:
{tool_result}

Explain the answer clearly and briefly.
"""

                response = llm.invoke(
                    messages + [
                        HumanMessage(content=tool_context)
                    ]
                )

                return {
                    "messages": messages + [
                        AIMessage(content=response.content)
                    ],
                    "final_answer": response.content
                }

            except Exception:
                pass

    response = llm.invoke(messages)

    return {
        "messages": messages + [
            AIMessage(content=response.content)
        ],
        "final_answer": response.content
    }


workflow = StateGraph(AgentState)

workflow.add_node("agent", agent_node)

workflow.set_entry_point("agent")

workflow.add_edge("agent", END)

graph = workflow.compile()


def run_agent(user_input: str, conversation_history: str) -> str:
    system_prompt = load_soul()

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(
            content=f"""
Conversation History:

{conversation_history}

Current User Message:

{user_input}
"""
        )
    ]

    result = graph.invoke(
        {
            "messages": messages,
            "final_answer": ""
        }
    )

    return result["final_answer"]