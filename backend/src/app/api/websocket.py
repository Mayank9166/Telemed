"""WebSocket router."""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends
from app.deps import get_current_user
from app.ws import manager
from app.core.logging import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.websocket("/doctor/{doctor_id}")
async def websocket_doctor(websocket: WebSocket, doctor_id: int):
    """WebSocket endpoint for doctor real-time updates."""
    await manager.connect(websocket, "doctor", doctor_id)
    try:
        while True:
            # Keep connection alive
            data = await websocket.receive_text()
            # Echo back for ping/pong
            await websocket.send_json({"type": "pong", "data": data})
    except WebSocketDisconnect:
        manager.disconnect(websocket, "doctor", doctor_id)


@router.websocket("/patient/{patient_id}")
async def websocket_patient(websocket: WebSocket, patient_id: int):
    """WebSocket endpoint for patient real-time updates."""
    await manager.connect(websocket, "patient", patient_id)
    try:
        while True:
            # Keep connection alive
            data = await websocket.receive_text()
            # Echo back for ping/pong
            await websocket.send_json({"type": "pong", "data": data})
    except WebSocketDisconnect:
        manager.disconnect(websocket, "patient", patient_id)
