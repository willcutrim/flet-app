from dataclasses import dataclass


@dataclass
class CustomerDTO:
    id: int
    name: str
    phone: str
    email: str
    document: str
    birth_date: str
    notes: str
    active: bool
