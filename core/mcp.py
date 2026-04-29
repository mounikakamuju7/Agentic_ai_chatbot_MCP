import uuid
import time
from typing import Any, Dict, Optional, List, Callable
from pydantic import BaseModel, Field

class MCPMessage(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    trace_id: str
    type: str
    sender: str
    receiver: str
    timestamp: float = Field(default_factory=time.time)
    payload: Dict[str, Any] = Field(default_factory=dict)

class MessageBus:
    def __init__(self):
        self._subscribers: Dict[str, List[Callable]] = {}
        self.logs: List[MCPMessage] = []
    
    def subscribe(self, receiver_name: str, callback: Callable[[MCPMessage], None]):
        if receiver_name not in self._subscribers:
            self._subscribers[receiver_name] = []
        self._subscribers[receiver_name].append(callback)
    
    def publish(self, message: MCPMessage):
        self.logs.append(message)
        if message.receiver in self._subscribers:
            for callback in self._subscribers[message.receiver]:
                callback(message)
