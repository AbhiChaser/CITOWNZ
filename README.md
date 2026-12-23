# CITOWNZ 🌆
### Your Own City Assistant

**Explore your city. Stay informed. Get things done.**

CITOWNZ is an AI-powered city assistant designed to make everyday city-related information more accessible through natural conversations. Instead of switching between multiple platforms, users can simply ask questions and let the AI assistant find relevant information.

Powered by **Mistral AI and LangChain**, CITOWNZ uses an agent-based architecture to understand user requests and invoke external tools when necessary.

## ✨ Features

- **Conversational AI:** Interact with the assistant using natural language.
- **Weather Information:** Get current weather information for a specified city.
- **City News:** Retrieve the latest news and updates related to a city.
- **AI Tool Calling:** Automatically identifies when external tools are needed to answer a query.
- **Human-in-the-Loop Approval:** Users can review and approve or reject tool calls before execution.
- **Interactive Web Interface:** Chat with CITOWNZ through a modern React-based interface.
- **Session Management:** Maintains conversation context using session identifiers.

## 🛠️ Tech Stack

| Component | Technologies |
|---|---|
| Frontend | React.js, Vite, CSS |
| Backend | Python, FastAPI |
| AI Model | Mistral AI (`mistral-small-2506`) |
| AI Framework | LangChain / LangGraph |
| Weather API | OpenWeather |
| News Search | Tavily |
| Environment Management | Python dotenv |

## 🧠 How It Works

CITOWNZ follows an AI-agent workflow:

1. The user enters a query through the React chat interface.
2. The frontend sends the query to the FastAPI backend.
3. The AI agent processes the request using the Mistral model.
4. If external information is required, the agent selects an appropriate tool.
5. CITOWNZ requests user approval before executing the tool.
6. Once approved, the selected tool retrieves the required information.
7. The agent processes the tool output and generates a response.
8. The response is displayed in the chat interface.

### Agent Workflow

```text
             User
               |
               v
       React Frontend
               |
               v
        FastAPI Backend
               |
               v
          Mistral AI
               |
       Does it need a tool?
          /          \
        No            Yes
        |              |
        |       Human Approval
        |          /      \
        |       Reject   Approve
        |         |        |
        |       Cancel   Execute Tool
        |                  |
        |             Weather / News
        |                  |
        +--------+---------+
                 |
                 v
          AI Final Response
                 |
                 v
           Chat Interface
```

## 📁 Project Structure

```text
CITOWNZ/
│
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   ├── .env.example
│   └── .env
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── ...
│   ├── index.html
│   └── package.json
│
├── .gitignore
└── README.md
```

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/AbhiChaser/CITOWNZ.git
cd CITOWNZ
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file using the example:

```powershell
copy .env.example .env
```

Add your API credentials to `.env`:

```env
MISTRAL_API_KEY=your_mistral_api_key
OPENWEATHER_API_KEY=your_openweather_api_key
TAVILY_API_KEY=your_tavily_api_key
MISTRAL_MODEL=mistral-small-2506
```

Start the backend server:

```bash
uvicorn main:app --reload --port 8000
```

The backend will be available at:

`http://localhost:8000`

### 3. Frontend Setup

Open another terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install the dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Open the local URL provided by Vite, usually:

`http://localhost:5173`

## 🔑 API Credentials

CITOWNZ requires API credentials from the following services:

- **Mistral AI:** [console.mistral.ai](https://console.mistral.ai/)
- **OpenWeather:** [openweathermap.org](https://openweathermap.org/api)
- **Tavily:** [tavily.com](https://tavily.com/)

Keep your API keys private. Never commit your `.env` file to GitHub.

## 🔐 Human-in-the-Loop

One of CITOWNZ's key features is human-in-the-loop tool execution.

Rather than allowing the AI agent to execute every external tool automatically, the system pauses when a tool call requires approval.

The user can then:

- **Approve:** Allow the requested tool to execute.
- **Reject:** Prevent the tool from executing.

This introduces a layer of user control and makes the agent's tool-calling workflow more transparent.

## 🚀 Future Improvements

- Location-aware recommendations and nearby services.
- Restaurant discovery and reservation assistance.
- Public transport and navigation information.
- City events and entertainment discovery.
- Personalized recommendations based on user preferences.
- Voice-based conversations.
- Improved multi-tool agent workflows.
- Persistent conversation history.

## 🎯 Project Objective

The goal of CITOWNZ is to build an intelligent city companion that brings useful city services and information into a single conversational interface.

It explores how AI agents, external APIs, and human-in-the-loop workflows can work together to create practical, user-oriented applications.

---

**CITOWNZ — One conversation. Your entire city.**