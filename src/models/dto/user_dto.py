from dataclasses import dataclass


@dataclass
class UserDTO:
    id: int
    name: str
    email: str
    phone: str
    role: str
    active: bool
