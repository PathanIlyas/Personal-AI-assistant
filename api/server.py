import uvicorn
import threading
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes import settings, chat, memory, automation
from config.settings import settings as env_settings
from utils.logger import get_logger

logger = get_logger("api_server")

app = FastAPI(
    title=env_settings.APP_NAME,
    description="Internal API for Maze Desktop AI Assistant",
    version="1.0.0"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(settings.router, prefix="/api")
app.include_router(chat.router, prefix="/api")
app.include_router(memory.router, prefix="/api")
app.include_router(automation.router, prefix="/api")

@app.get("/")
def read_root():
    return {
        "status": "online",
        "app": env_settings.APP_NAME,
        "version": "1.0.0"
    }

class APIServerThread(threading.Thread):
    def __init__(self, host: str, port: int):
        super().__init__()
        self.daemon = True
        self.host = host
        self.port = port
        self.server = None

    def run(self):
        logger.info(f"Starting FastAPI internal server at http://{self.host}:{self.port}")
        config = uvicorn.Config(
            app=app,
            host=self.host,
            port=self.port,
            log_level="warning",
            loop="asyncio"
        )
        self.server = uvicorn.Server(config)
        self.server.run()

    def stop(self):
        if self.server:
            logger.info("Stopping FastAPI server...")
            self.server.should_exit = True

# Global Server Thread Reference
_server_thread = None

def start_server() -> APIServerThread:
    """Launches the API server in a separate daemon thread."""
    global _server_thread
    if _server_thread and _server_thread.is_alive():
        logger.warning("FastAPI server is already running.")
        return _server_thread
        
    _server_thread = APIServerThread(host=env_settings.API_HOST, port=env_settings.API_PORT)
    _server_thread.start()
    return _server_thread

def stop_server():
    """Signals the API server thread to shut down."""
    global _server_thread
    if _server_thread:
        _server_thread.stop()
        _server_thread = None
