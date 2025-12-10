from abc import ABC, abstractmethod
from typing import Optional, List

from app.domain.entities.account import Account


class AccountRepositoryInterface(ABC):
    @abstractmethod
    def get(self, account_id: int) -> Optional[Account]:
        pass

    @abstractmethod
    def get_by_login(self, login: str) -> Optional[Account]:
        pass

    @abstractmethod
    def create(self, account: Account) -> Account:
        pass

    @abstractmethod
    def update(self, account: Account) -> Account:
        pass

    @abstractmethod
    def list(self) -> List[Account]:
        pass

    @abstractmethod
    def get_least_used(self) -> Optional[Account]:
        pass

    @abstractmethod
    def increment_api_tokens(self, account_id: int, tokens: int = 1) -> None:
        pass