import click
import uvicorn


@click.command()
@click.option("--host", default="127.0.0.1", help="Host to bind to")
@click.option("--port", default=8000, type=int, help="Port to bind to")
@click.option("--reload", is_flag=True, help="Enable auto-reload")
def serve(host, port, reload):
    """Start the MiniFi API server."""
    from src.core.db import init_db

    init_db()
    uvicorn.run(
        "src.api.app:create_app",
        host=host,
        port=port,
        reload=reload,
        factory=True,
    )
