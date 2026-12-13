"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply
from model_tools import tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


async def model_step(state: dict) -> dict:
    """Call the AI model, update conversation and state."""
    result = await call_model(state["conversation"], state["tools"])
    
    state["ai_calls"] += 1
    state["conversation"].append(result["content"])
    state["steps"].append(ai_step(state["ai_calls"], result))
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    state["reply"] = result["text"]
    state["last_tool_calls"] = result["tool_calls"]
    
    return state


async def tool_step(state: dict) -> dict:
    """Call the requested tools, update conversation and state."""
    calls_and_results = []
    
    for call in state["last_tool_calls"]:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
        except Exception as e:
            result = e
        seconds = round(time.time() - start, 2)
        
        state["tool_results"].append({"name": call.name, "data": result})
        state["steps"].append(make_tool_step(call.name, result, seconds))
        calls_and_results.append((call, result))
    
    state["conversation"].append(tool_reply(calls_and_results))
    return state


def route_after_model(state: dict) -> str:
    """Decide where to go after the model step: end or continue to tools."""
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    if state["reply"] and not state["last_tool_calls"]:
        return END
    return "tool_step"


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Initialize state
    initial_state = {
        "session": session,
        "asker_id": asker_id,
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": await list_tools(session),
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "reply": "",
        "last_tool_calls": [],
    }
    
    # Build the graph
    graph = StateGraph(dict)
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step)
    graph.set_entry_point("model_step")
    graph.add_conditional_edges(
        "model_step",
        route_after_model,
        {END: END, "tool_step": "tool_step"}
    )
    graph.add_edge("tool_step", "model_step")
    app = graph.compile()
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
