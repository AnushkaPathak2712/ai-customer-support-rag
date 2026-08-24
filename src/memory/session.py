from typing import List, Dict, Optional

class SessionMemory:
    def __init__(self):
        self.history: List[Dict[str, str]] = []  # [{"role": "user"|"assistant", "content": "..."}]
        self.last_order_id: Optional[str] = None
    
    def add_message(self, role: str, content: str):
        self.history.append({"role": role, "content": content})
        # Keep only last 5 messages to prevent token explosion
        if len(self.history) > 5:
            self.history = self.history[-5:]
    
    def get_context(self) -> List[Dict[str, str]]:
        return self.history