from contextlib import asynccontextmanager

from mcp.server.transport_security import TransportSecuritySettings

from app.mcp.server import mcp
import app.mcp.tools


transport_security = TransportSecuritySettings(
    enable_dns_rebinding_protection=True,
    allowed_hosts=[
        "twiggy-genie-7cc4.onrender.com",
        "localhost:8000",
        "127.0.0.1:8000",
    ],
)

mcp_app = mcp.streamable_http_app(
    streamable_http_path="/mcp",
    json_response=True,
    stateless_http=True,
    transport_security=transport_security,
)


@asynccontextmanager
async def lifespan(app):
    async with mcp.session_manager.run():
        yield