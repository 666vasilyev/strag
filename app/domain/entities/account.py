from dataclasses import dataclass
from typing import Dict, Any


@dataclass(slots=True)
class Account:
    id: int
    login: str
    access_token: str
    api_tokens_spent: int = 0
    is_active: bool = True
    
    def to_dict(self) -> Dict[str, Any]:
        """Преобразует доменную сущность VK аккаунта в словарь."""
        return {
            "id": self.id,
            "login": self.login,
            "access_token": "***",  # Скрываем пароль
            "api_tokens_spent": self.api_tokens_spent,
            "is_active": self.is_active,
        }
