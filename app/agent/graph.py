"""
from langchain_core.messages import SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from app.agent.prompts import SYSTEM_PROMPT
from app.agent.tools import TOOLS
from app.core.config import get_settings


def build_graph():
    settings = get_settings()

    llm = ChatOpenAI(
        model=settings.openai_model,
        api_key=settings.openai_api_key,
        temperature=0,
    )
    # Tell the model which tools exist (names, descriptions, arguments)
    llm_with_tools = llm.bind_tools(TOOLS)

    # NODE 1: call the LLM. It either answers or requests tool calls.
    async def agent_node(state: MessagesState):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
        response = await llm_with_tools.ainvoke(messages)
        return {"messages": [response]}

    # Build the graph
    builder = StateGraph(MessagesState)
    builder.add_node("agent", agent_node)
    builder.add_node("tools", ToolNode(TOOLS))   # NODE 2: runs requested tools

    builder.add_edge(START, "agent")
    # If the LLM asked for tools → go to "tools"; otherwise → END
    builder.add_conditional_edges("agent", tools_condition)
    builder.add_edge("tools", "agent")           # after tools, think again

    # MemorySaver remembers conversations per thread_id (in RAM only)
    return builder.compile(checkpointer=MemorySaver())
"""

from langchain_core.messages import SystemMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from app.agent.llm import get_llm
from app.agent.prompts import SYSTEM_PROMPT
from app.agent.tools import TOOLS


def build_graph():
    llm = get_llm()                       # Ollama or OpenAI, decided by .env
    llm_with_tools = llm.bind_tools(TOOLS)

    async def agent_node(state: MessagesState):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
        response = await llm_with_tools.ainvoke(messages)
        return {"messages": [response]}

    builder = StateGraph(MessagesState)
    builder.add_node("agent", agent_node)
    builder.add_node("tools", ToolNode(TOOLS))

    builder.add_edge(START, "agent")
    builder.add_conditional_edges("agent", tools_condition)
    builder.add_edge("tools", "agent")

    return builder.compile(checkpointer=MemorySaver())
