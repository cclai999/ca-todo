import uuid
from dataclasses import dataclass, field

@dataclass
class TodoItem:
    title: str
    completed: bool = False
    id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def mark_as_completed(self):
        self.completed = True

    def mark_as_incomplete(self):
        self.completed = False

    def update_title(self, new_title: str):
        if not new_title:
            raise ValueError("Title cannot be empty.")
        self.title = new_title