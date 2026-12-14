import asyncio
from fastapi import FastAPI
from fastapi.responses import StreamingResponse

app = FastAPI()

@app.post("/ask")
async def ask():
    async def pieces():
        for word in ["fake", "AI", "answer"]:
            await asyncio.sleep(1)
            yield f"event: message\ndata:{word}\n\n"
        yield "event: done\ndata:finished\n\n"
    return StreamingResponse(pieces(), media_type="text/event-stream")