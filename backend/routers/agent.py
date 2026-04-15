import os
import sys
import asyncio
from fastapi import APIRouter, WebSocket

router = APIRouter()

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "agent"))
try:
    from agent import run_agent
except ImportError:
    run_agent = None

def run_agent_sync(user_input: str, log_cb) -> str:
    import sys
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())
    
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(run_agent(user_input, log_callback=log_cb))
    finally:
        loop.close()

# WebSockets Endpoint to run the agent to stream logs and final result to the frontend  
@router.websocket("/ws/agent")
async def agent_websocket(websocket: WebSocket):
    await websocket.accept()
    data = await websocket.receive_json()
    user_input = data.get("task", "")

    loop = asyncio.get_event_loop()

    def log_callback(msg: str):
        # Safely schedule the coroutine from the sync log_callback context 
        asyncio.run_coroutine_threadsafe(
            websocket.send_json({"type": "log", "message": msg}),
            loop
        )

    try:
        if run_agent:
            # Run the agent in a dedicated background thread with a clean Proactor loop 
            result = await asyncio.to_thread(run_agent_sync, user_input, log_callback)
            await websocket.send_json({"type": "result", "message": result})
        else:
            raise Exception("run_agent not imported correctly")
    except Exception as e:
        await websocket.send_json({"type": "error", "message": str(e)})
    finally:
        await websocket.close()
