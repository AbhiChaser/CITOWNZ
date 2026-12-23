
from dotenv import load_dotenv
import os
import requests
from typing import Any

load_dotenv()

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import tool
from langchain_core.messages import ToolMessage
from langchain.agents import create_agent
from langchain.agents.middleware import wrap_tool_call

from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver

from tavily import TavilyClient


# ==========================================
# CONFIGURATION
# ==========================================

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")


# ==========================================
# TOOLS
# ==========================================

@tool
def get_weather(city: str) -> str:
    """Get the current weather information of a city in India."""

    if not OPENWEATHER_API_KEY:
        return "Error: OpenWeather API key is not configured."

    url = "https://api.openweathermap.org/data/2.5/weather"

    try:
        response = requests.get(
            url,
            params={
                "q": f"{city},IN",
                "appid": OPENWEATHER_API_KEY,
                "units": "metric",
            },
            timeout=15,
        )

        response.raise_for_status()
        data = response.json()

    except requests.RequestException as exc:
        return f"Weather service error: {exc}"

    if str(data.get("cod")) != "200":
        return f"Error: {data.get('message', 'Could not fetch weather.')}"

    temperature = data["main"]["temp"]
    feels_like = data["main"]["feels_like"]
    humidity = data["main"]["humidity"]
    description = data["weather"][0]["description"]

    return (
        f"Weather in {city}:\n"
        f"Condition: {description}\n"
        f"Temperature: {temperature}°C\n"
        f"Feels like: {feels_like}°C\n"
        f"Humidity: {humidity}%"
    )


# Initialize Tavily client

tavily_client = (
    TavilyClient(api_key=TAVILY_API_KEY)
    if TAVILY_API_KEY
    else None
)


@tool
def get_news(city: str) -> str:
    """Get the latest news and updates about a city."""

    if tavily_client is None:
        return "Error: Tavily API key is not configured."

    try:
        response = tavily_client.search(
            query=f"latest news in {city}",
            search_depth="basic",
            max_results=3,
        )

    except Exception as exc:
        return f"News search error: {exc}"

    results = response.get("results", [])

    if not results:
        return f"No recent news found for {city}."

    news_list = []

    for item in results:
        title = item.get("title", "No title available")
        url = item.get("url", "")
        content = item.get("content", "")

        news_list.append(
            f"Title: {title}\n"
            f"URL: {url}\n"
            f"Summary: {content[:250]}"
        )

    return f"Latest news in {city}:\n\n" + "\n\n".join(news_list)


# ==========================================
# GEMINI MODEL
# ==========================================

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
llm = ChatGoogleGenerativeAI(
    model=GEMINI_MODEL,
    google_api_key=GEMINI_API_KEY,
    temperature=0.7,
)


# ==========================================
# HUMAN APPROVAL MIDDLEWARE
# ==========================================

@wrap_tool_call
def human_approval(request, handler):
    """
    Pause tool execution and request approval
    from the frontend before executing a tool.
    """

    tool_call = request.tool_call

    approved = interrupt({
        "type": "tool_approval",
        "tool_name": tool_call["name"],
        "tool_args": tool_call.get("args", {}),
        "message": f"CITOWNZ wants to use {tool_call['name']}.",
    })

    if not approved:
        return ToolMessage(
            content=(
                f"Tool '{tool_call['name']}' "
                "was denied by the user."
            ),
            tool_call_id=tool_call["id"],
        )

    return handler(request)


# ==========================================
# AGENT INITIALIZATION
# ==========================================

checkpointer = InMemorySaver()

agent = create_agent(
    model=llm,

    tools=[
        get_weather,
        get_news,
    ],

    system_prompt=(
        "You are CITOWNZ, a helpful and intelligent city assistant. "
        "Your purpose is to help users explore cities and access "
        "useful city-related information.\n\n"

        "You can use the weather tool to retrieve current weather "
        "and the news tool to retrieve recent city news.\n\n"

        "Use tools whenever they are relevant to the user's request. "
        "Do not invent real-time information.\n\n"

        "If a user denies a tool call, respect their decision. "
        "Never claim that a denied tool was successfully executed.\n\n"

        "Keep your responses friendly, informative, and concise."
    ),

    middleware=[
        human_approval,
    ],

    checkpointer=checkpointer,
)


# ==========================================
# FASTAPI APPLICATION
# ==========================================

app = FastAPI(
    title="CITOWNZ API",
    description="AI-powered City Assistant using Google Gemini",
    version="3.0",
)


# CORS configuration

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# REQUEST MODELS
# ==========================================

class ChatRequest(BaseModel):
    session_id: str
    message: str


class ApprovalRequest(BaseModel):
    session_id: str
    approved: bool


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def session_config(session_id: str) -> dict[str, Any]:
    """Create a LangGraph session configuration."""

    return {
        "configurable": {
            "thread_id": session_id,
        }
    }


def serialize_result(result: dict[str, Any]) -> dict[str, Any]:
    """
    Convert agent output into JSON-compatible
    responses for the React frontend.
    """

    interrupts = result.get("__interrupt__", [])

    # Tool approval required

    if interrupts:

        value = interrupts[0].value

        return {
            "status": "approval_required",

            "tool": {
                "name": value.get("tool_name", "unknown"),
                "args": value.get("tool_args", {}),
                "description": value.get(
                    "message",
                    "Approve this tool call?"
                ),
            },
        }

    # Agent completed its response

    messages = result.get("messages", [])

    last_message = messages[-1] if messages else None

    content = (
        getattr(
            last_message,
            "content",
            "I couldn't generate a response."
        )
        if last_message
        else "I couldn't generate a response."
    )

    if not isinstance(content, str):
        content = str(content)

    return {
        "status": "complete",
        "reply": content,
    }


# ==========================================
# API ROUTES
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Welcome to CITOWNZ!",
        "description": "Your Own City Assistant",
        "status": "running",
    }


@app.get("/health")
def health():

    return {
        "status": "ok",
        "app": "CITOWNZ",
        "model": GEMINI_MODEL,
    }


# ==========================================
# CHAT ENDPOINT
# ==========================================

@app.post("/chat")
def chat(request: ChatRequest):

    if not GEMINI_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="GEMINI_API_KEY is missing from backend/.env",
        )

    try:

        result = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": request.message,
                    }
                ]
            },

            config=session_config(request.session_id),
        )

        return serialize_result(result)

    except Exception as exc:

        raise HTTPException(
            status_code=502,
            detail=f"Agent error: {exc}",
        )


# ==========================================
# TOOL APPROVAL ENDPOINT
# ==========================================

@app.post("/tool-decision")
def tool_decision(request: ApprovalRequest):

    try:

        result = agent.invoke(
            Command(
                resume=request.approved,
            ),

            config=session_config(request.session_id),
        )

        return serialize_result(result)

    except Exception as exc:

        raise HTTPException(
            status_code=502,
            detail=f"Tool approval error: {exc}",
        )


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )