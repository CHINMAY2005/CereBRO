from dataclasses import dataclass
from typing import Literal

Role = Literal["user", "assistant", "system"]

@dataclass
class Message:
    role: Role
    content: str
