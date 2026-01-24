from contextlib import asynccontextmanager
import asyncio

@asynccontextmanager
async def lifespan(app):
    print("🚀 App starting...")
    yield
    print("🛑 App shutting down...")

    # Cancel all background tasks safely
    tasks = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
    for task in tasks:
        task.cancel()

    await asyncio.gather(*tasks, return_exceptions=True)
    print("✅ Clean shutdown complete")
