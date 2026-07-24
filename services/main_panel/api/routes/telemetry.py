import asyncio
import math
import random
from datetime import datetime, timezone
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

telemetry_router = APIRouter(tags=["telemetry"])

@telemetry_router.websocket("/ws/telemetry")
async def telemetry_ws(websocket: WebSocket):
    await websocket.accept()
    t = 0.0
    try:
        while True:
            t += 0.25
            value = 100 + 3 * math.sin(t) + random.uniform(-1.5, 1.5)
            await websocket.send_json({
                "ts": datetime.now(timezone.utc).isoformat(),
                "device_id": "mock-01",
                "metric": "TDS",
                "value": round(value, 2),
            })
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        return
