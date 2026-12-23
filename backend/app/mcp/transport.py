from contextlib import asynccontextmanager

from app.mcp.server import mcp

# Register all eight commerce tools.
import app.mcp.tools


mcp_app = mcp.streamable_http_app(
    streamable_http_path="/mcp",
    json_response=True,
    stateless_http=True
)


@asynccontextmanager
async def lifespan(app):

    async with mcp.session_manager.run():

        yield