
from typing import TypedDict, Annotated, Literal
from langgraph.graph import StateGraph, END, START
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage
import operator
import os

# Define the state
class AgentState(TypedDict):
    """State that flows through the graph"""
    question: str
    research_plan: list[str]
    research_results: list[dict]
    final_report: str
    current_step: int
    messages: Annotated[list, operator.add]

# Initialize LLM
def get_llm():
    """Get OpenAI LLM with API key from environment"""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY not found in environment")
    
    return ChatOpenAI(
        model="gpt-4o-mini",  # Using mini for cost efficiency
        temperature=0,
        api_key=api_key
    )

def planner_node(state: AgentState) -> AgentState:
    """
    Planning Agent: Creates research plan
    """
    print("🧠 Planning Agent: Creating research plan...")
    
    llm = get_llm()
    
    prompt = f"""You are a research planner. Break down this question into 3-4 specific research steps.

Question: {state['question']}

Return ONLY a numbered list of research steps, nothing else.
Example format:
1. Research current state of the topic
2. Find key papers and sources
3. Analyze recent developments
4. Summarize findings
"""
    
    response = llm.invoke([HumanMessage(content=prompt)])
    
    # Parse the response into steps
    lines = response.content.strip().split('\n')
    plan = [line.strip() for line in lines if line.strip() and any(c.isdigit() for c in line[:3])]
    
    # Fallback plan if parsing fails
    if not plan:
        plan = [
            "1. Research current state of the topic",
            "2. Find key papers and sources", 
            "3. Analyze recent developments",
            "4. Summarize findings"
        ]
    
    state["research_plan"] = plan
    state["current_step"] = 0
    state["messages"].append(f"✅ Created plan with {len(plan)} steps")
    
    return state

def researcher_node(state: AgentState) -> AgentState:
    """
    Research Agent: Executes research steps
    """
    step_num = state["current_step"]
    total_steps = len(state["research_plan"])
    
    print(f"🔍 Research Agent: Step {step_num + 1}/{total_steps}")
    
    if step_num >= total_steps:
        return state
    
    current_step = state["research_plan"][step_num]
    
    llm = get_llm()
    
    # Simulate research with LLM (in production, use Tavily API)
    prompt = f"""You are a research assistant. Conduct research on this specific step:

{current_step}

Original question context: {state['question']}

Provide:
1. Key findings (2-3 bullet points)
2. Important insights
3. Relevant data or statistics

Be concise and factual.
"""
    
    response = llm.invoke([HumanMessage(content=prompt)])
    
    result = {
        "step": current_step,
        "findings": response.content,
        "sources": ["Research conducted via LLM"]
    }
    
    state["research_results"].append(result)
    state["current_step"] += 1
    state["messages"].append(f"✅ Completed: {current_step}")
    
    return state

def writer_node(state: AgentState) -> AgentState:
    """
    Writing Agent: Synthesizes final report
    """
    print("✍️ Writing Agent: Creating final report...")
    
    llm = get_llm()
    
    # Compile all findings
    findings_text = "\n\n".join([
        f"Step {i+1}: {r['step']}\n{r['findings']}" 
        for i, r in enumerate(state["research_results"])
    ])
    
    prompt = f"""You are a research writer. Write a comprehensive report based on these research findings.

Original Question: {state['question']}

Research Findings:
{findings_text}

Write a clear, well-structured report with:
1. Executive Summary (2-3 sentences)
2. Key Findings (organized by topic)
3. Analysis and Insights
4. Conclusion

Keep it professional and concise.
"""
    
    response = llm.invoke([HumanMessage(content=prompt)])
    
    state["final_report"] = response.content
    state["messages"].append("✅ Final report completed")
    
    return state

def should_continue_research(state: AgentState) -> Literal["continue", "write"]:
    """
    Decision node: Continue research or move to writing?
    """
    if state["current_step"] < len(state["research_plan"]):
        return "continue"
    else:
        return "write"

def create_research_graph():
    """
    Build the LangGraph workflow
    """
    # Initialize graph
    workflow = StateGraph(AgentState)
    
    # Add nodes
    workflow.add_node("planner", planner_node)
    workflow.add_node("researcher", researcher_node)
    workflow.add_node("writer", writer_node)
    
    # Add edges (updated for LangGraph 0.2.x)
    workflow.add_edge(START, "planner")
    workflow.add_edge("planner", "researcher")
    
    # Conditional edge: continue research or write
    workflow.add_conditional_edges(
        "researcher",
        should_continue_research,
        {
            "continue": "researcher",  # Loop back
            "write": "writer"
        }
    )
    
    workflow.add_edge("writer", END)
    
    # Compile
    app = workflow.compile()
    
    return app

# Test the graph
if __name__ == "__main__":
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    graph = create_research_graph()
    
    # Initial state
    initial_state: AgentState = {
        "question": "What are the latest developments in LangGraph?",
        "research_plan": [],
        "research_results": [],
        "final_report": "",
        "current_step": 0,
        "messages": []
    }
    
    # Run the graph
    print("\n🚀 Starting research agent...\n")
    result = graph.invoke(initial_state)
    
    print("\n" + "="*70)
    print("RESEARCH COMPLETE")
    print("="*70)
    print(f"\nQuestion: {result['question']}")
    print(f"Steps completed: {result['current_step']}")
    print(f"\n{'='*70}")
    print("FINAL REPORT")
    print("="*70)
    print(result["final_report"])
    print("\n" + "="*70)