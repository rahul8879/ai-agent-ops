
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import os
from dotenv import load_dotenv

# Load environment first
load_dotenv()

# Import after loading env
from src.graph import create_research_graph

app = FastAPI(
    title="AI Research Assistant",
    description="Agentic AI system for automated research using LangGraph",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the graph (lazy loading)
_research_graph = None

def get_research_graph():
    global _research_graph
    if _research_graph is None:
        _research_graph = create_research_graph()
    return _research_graph

class ResearchRequest(BaseModel):
    question: str
    
class ResearchResponse(BaseModel):
    question: str
    report: str
    steps_completed: int
    messages: list[str]

@app.get("/")
def root():
    return {
        "message": "AI Research Assistant API 🤖",
        "status": "healthy",
        "version": "1.0.0",
        "endpoints": {
            "research": "/research (POST) - Conduct research",
            "health": "/health (GET) - Health check",
            "status": "/status (GET) - Check configuration"
        }
    }

@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "ai-research-assistant",
        "openai_configured": bool(os.getenv("OPENAI_API_KEY"))
    }

@app.post("/research", response_model=ResearchResponse)
async def conduct_research(request: ResearchRequest):
    """
    Main endpoint: Conduct research on a question
    """
    try:
        # Check if API key is configured
        if not os.getenv("OPENAI_API_KEY"):
            raise HTTPException(
                status_code=500,
                detail="OPENAI_API_KEY not configured. Please set it in .env file"
            )
        
        # Get the graph
        research_graph = get_research_graph()
        
        # Initial state
        initial_state = {
            "question": request.question,
            "research_plan": [],
            "research_results": [],
            "final_report": "",
            "current_step": 0,
            "messages": []
        }
        
        # Run the research graph
        result = research_graph.invoke(initial_state)
        
        return ResearchResponse(
            question=request.question,
            report=result["final_report"],
            steps_completed=result["current_step"],
            messages=result["messages"]
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/status")
def get_status():
    """Check if API keys are configured"""
    openai_key = os.getenv("OPENAI_API_KEY")
    
    return {
        "openai_configured": bool(openai_key),
        "openai_key_length": len(openai_key) if openai_key else 0,
        "model": "gpt-4o-mini",
        "environment": os.getenv("ENVIRONMENT", "development")
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)