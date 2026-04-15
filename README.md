# IT Support AI Agent

An autonomous AI agent that takes natural-language IT requests and executes them on a mock admin panel using browser automation. It simulates the actions of a human employee by interacting with the UI directly.

**🌐 Live Demo:** [https://it-support-agent.onrender.com/](https://it-support-agent.onrender.com/)

## 🏗️ Architecture

The system uses a **Unified Hosting** model where a single FastAPI backend serves both the React frontend and the IT management logic:

1.  **Chat Interface (Frontend)**: React 19 + Tailwind CSS. Served at the root path `/`.
2.  **Admin Panel (Mock IT System)**: FastAPI + Jinja2 templates. Served at `/admin`. This is the target for the AI agent.
3.  **Real-time Logic**: WebSockets stream logs and results from the agent to the UI instantly.
4.  **Intent Parsing**: Gemini 2.5 Flash using structured JSON output to extract actions and parameters.
5.  **Browser Automation**: Playwright targeting the `/admin` endpoints. Uses headless mode in production/Docker and visible mode for local development.

## 🚀 Quick Start (Docker - Recommended)

The project is highly optimized for Docker with a multi-stage, layered-cache build.

```bash
# 1. Build the optimized image (~800MB)
docker build -t it-support-agent .

# 2. Run the container
docker run -p 8000:8000 --env-file .env it-support-agent
```
*   **Chat UI**: [http://localhost:8000](http://localhost:8000)
*   **Admin Panel**: [http://localhost:8000/admin](http://localhost:8000/admin) (Login: `admin@company.com` / `admin123`)

## 🛠️ Local Development

### Prerequisites
- Python 3.12+
- Node.js 20+
- Gemini API key from [Google AI Studio](https://aistudio.google.com/)

### Setup
1.  **Install Backend & Agent**:
    ```bash
    pip install -r requirements.txt
    playwright install chromium
    cp .env.example .env
    # Add your GEMINI_API_KEY to .env
    ```
2.  **Environment Variables**:
    - `GEMINI_API_KEY`: Your Google AI key.
    - `HEADLESS`: Set to `false` to see the browser window move during tasks (recommended). Set to `true` for cloud/Docker.

3.  **Run Application**:
    ```bash
    # Run from the root directory
    uvicorn backend.main:app --reload --port 8000
    ```

## 📝 Example Tasks

Input these into the Chat UI to trigger the agent:
- Create user sarah@company.com with admin role
- Reset password for alice@company.com
- Deactivate bob@company.com
- Assign Slack license to alice@company.com
- **Conditional Logic**: "If intern@company.com does not exist, create as viewer and assign Zoom"

---
Created by Bharat Dangi
