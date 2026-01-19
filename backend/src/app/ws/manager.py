"""WebSocket connection manager."""
import json
from typing import Dict, Set, Any
from fastapi import WebSocket
from app.core.logging import get_logger

logger = get_logger(__name__)


class ConnectionManager:
    """Manage WebSocket connections."""
    
    def __init__(self):
        """Initialize connection manager."""
        # Active connections: {resource_type: {resource_id: Set[WebSocket]}}
        self.active_connections: Dict[str, Dict[int, Set[WebSocket]]] = {
            "doctor": {},
            "patient": {},
        }
    
    async def connect(self, websocket: WebSocket, resource_type: str, resource_id: int):
        """Accept and store new connection."""
        await websocket.accept()
        
        if resource_type not in self.active_connections:
            self.active_connections[resource_type] = {}
        
        if resource_id not in self.active_connections[resource_type]:
            self.active_connections[resource_type][resource_id] = set()
        
        self.active_connections[resource_type][resource_id].add(websocket)
        logger.info(f"WebSocket connected: {resource_type}/{resource_id}")
    
    def disconnect(self, websocket: WebSocket, resource_type: str, resource_id: int):
        """Remove connection."""
        if (resource_type in self.active_connections and 
            resource_id in self.active_connections[resource_type]):
            self.active_connections[resource_type][resource_id].discard(websocket)
            
            # Clean up empty sets
            if not self.active_connections[resource_type][resource_id]:
                del self.active_connections[resource_type][resource_id]
        
        logger.info(f"WebSocket disconnected: {resource_type}/{resource_id}")
    
    async def send_personal_message(
        self,
        message: Dict[str, Any],
        websocket: WebSocket
    ):
        """Send message to specific connection."""
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Error sending message: {e}")
    
    async def broadcast_to_resource(
        self,
        resource_type: str,
        resource_id: int,
        message: Dict[str, Any]
    ):
        """Broadcast message to all connections for a resource."""
        if (resource_type in self.active_connections and 
            resource_id in self.active_connections[resource_type]):
            
            connections = self.active_connections[resource_type][resource_id].copy()
            disconnected = []
            
            for connection in connections:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    logger.error(f"Error broadcasting to {resource_type}/{resource_id}: {e}")
                    disconnected.append(connection)
            
            # Remove disconnected clients
            for conn in disconnected:
                self.disconnect(conn, resource_type, resource_id)
    
    async def broadcast_slot_updated(self, doctor_id: int, slot_data: Dict[str, Any]):
        """Broadcast slot update to doctor's subscribers."""
        await self.broadcast_to_resource(
            "doctor",
            doctor_id,
            {
                "type": "slot_updated",
                "data": slot_data
            }
        )
    
    async def broadcast_slot_taken(self, doctor_id: int, appointment_data: Dict[str, Any]):
        """Broadcast slot taken notification."""
        await self.broadcast_to_resource(
            "doctor",
            doctor_id,
            {
                "type": "slot_taken",
                "data": appointment_data
            }
        )
    
    async def broadcast_appointment_status(
        self,
        patient_id: int,
        appointment_data: Dict[str, Any]
    ):
        """Broadcast appointment status change to patient."""
        await self.broadcast_to_resource(
            "patient",
            patient_id,
            {
                "type": "appointment_status_changed",
                "data": appointment_data
            }
        )


# Global connection manager instance
manager = ConnectionManager()


# Note for production:
# For multi-instance deployments, replace this in-process manager
# with Redis pub/sub or similar distributed message broker.
# Example architecture:
# - Each API instance subscribes to Redis channels
# - When broadcasting, publish to Redis channel
# - All instances receive and forward to their local WebSocket clients
