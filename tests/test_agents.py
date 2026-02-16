
import pytest
from src.graph import create_research_graph, AgentState

def test_planner_node():
    """Test planning agent"""
    from src.graph import planner_node
    
    state: AgentState = {
        "question": "What is LangGraph?",
        "research_plan": [],
        "research_results": [],
        "final_report": "",
        "current_step": 0,
        "messages": []
    }
    
    result = planner_node(state)
    
    assert len(result["research_plan"]) > 0
    assert result["current_step"] == 0
    assert len(result["messages"]) > 0

def test_graph_creation():
    """Test graph compilation"""
    graph = create_research_graph()
    assert graph is not None

@pytest.mark.asyncio
async def test_api_health():
    """Test API health endpoint"""
    from httpx import AsyncClient
    from src.main import app
    
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"