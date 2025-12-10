from sqlalchemy.orm import Session
from sqlalchemy import select, update
from typing import Optional, List
import logging

from app.domain.entities.account import Account
from app.domain.interfaces.account import AccountRepositoryInterface
from app.infrastructure.db.orm.models import AccountORM

logger = logging.getLogger(__name__)


class AccountRepositorySQLAlchemy(AccountRepositoryInterface):
	def __init__(self, session: Session) -> None:
		self.session = session

	def get(self, account_id: int) -> Optional[Account]:
		row = self.session.get(AccountORM, account_id)
		if not row:
			return None
		return Account(
			id=row.id,
			login=row.login,
			access_token=row.access_token,
			api_tokens_spent=row.api_tokens_spent,
			is_active=row.is_active,
		)


	def get_by_login(self, login: str) -> Optional[Account]:
		"""Получить аккаунт по логину"""
		stmt = select(AccountORM).where(AccountORM.login == login)
		result = self.session.execute(stmt)
		row = result.scalars().first()
		
		if not row:
			return None
			
		return Account(
			id=row.id,
			login=row.login,
			access_token=row.access_token,
			api_tokens_spent=row.api_tokens_spent,
			is_active=row.is_active,
		)

	def get_least_used(self) -> Optional[Account]:
		"""Получить аккаунт с наименьшим количеством потраченных токенов"""
		stmt = (
			select(AccountORM)
			.where(AccountORM.is_active == True)
			.order_by(AccountORM.api_tokens_spent.asc())
			.limit(1)
		)
		result = self.session.execute(stmt)
		row = result.scalars().first()
		
		if not row:
			return None
			
		return Account(
			id=row.id,
			login=row.login,
			access_token=row.access_token,
			api_tokens_spent=row.api_tokens_spent,
			is_active=row.is_active,
		)

	def create(self, account: Account) -> Account:
		"""Создать новый аккаунт"""
		account_orm = AccountORM(
			login=account.login,
			access_token=account.access_token,
			api_tokens_spent=account.api_tokens_spent,
			is_active=account.is_active,
		)
		self.session.add(account_orm)
		self.session.commit()
		self.session.refresh(account_orm)
		
		# Возвращаем аккаунт с обновленным ID
		return Account(
			id=account_orm.id,
			login=account_orm.login,
			access_token=account_orm.access_token,
			api_tokens_spent=account_orm.api_tokens_spent,
			is_active=account_orm.is_active,
		)

	def update_tokens_spent(self, account_id: int, tokens_spent: int) -> bool:
		"""Обновить количество потраченных токенов для аккаунта"""
		try:
			stmt = (
				update(AccountORM)
				.where(AccountORM.id == account_id)
				.values(api_tokens_spent=AccountORM.api_tokens_spent + tokens_spent)
			)
			result = self.session.execute(stmt)
			self.session.commit()
			
			if result.rowcount > 0:
				logger.info(f"✅ Обновлены токены для аккаунта {account_id}: +{tokens_spent}")
				return True
			else:
				logger.warning(f"⚠️ Аккаунт {account_id} не найден")
				return False
				
		except Exception as e:
			logger.error(f"❌ Ошибка обновления токенов для аккаунта {account_id}: {e}")
			self.session.rollback()
			return False

	def list(self) -> List[Account]:
		"""Получить список всех аккаунтов"""
		stmt = select(AccountORM)
		result = self.session.execute(stmt)
		accounts = []
		
		for row in result.scalars():
			accounts.append(Account(
				id=row.id,
				login=row.login,
				access_token=row.access_token,
				api_tokens_spent=row.api_tokens_spent,
				is_active=row.is_active,
			))
		
		return accounts

	def update(self, account: Account) -> Account:
		"""Обновить аккаунт"""
		try:
			stmt = (
				update(AccountORM)
				.where(AccountORM.id == account.id)
				.values(
					login=account.login,
					access_token=account.access_token,
					api_tokens_spent=account.api_tokens_spent,
					is_active=account.is_active,
				)
			)
			result = self.session.execute(stmt)
			self.session.commit()
			
			if result.rowcount > 0:
				logger.info(f"✅ Аккаунт {account.id} обновлен")
				return account
			else:
				logger.warning(f"⚠️ Аккаунт {account.id} не найден")
				raise ValueError(f"Аккаунт с ID {account.id} не найден")
				
		except Exception as e:
			logger.error(f"❌ Ошибка обновления аккаунта {account.id}: {e}")
			self.session.rollback()
			raise

	def increment_api_tokens(self, account_id: int, tokens: int = 1) -> None:
		"""Увеличить количество потраченных API токенов"""
		try:
			stmt = (
				update(AccountORM)
				.where(AccountORM.id == account_id)
				.values(api_tokens_spent=AccountORM.api_tokens_spent + tokens)
			)
			result = self.session.execute(stmt)
			self.session.commit()
			
			if result.rowcount > 0:
				logger.info(f"✅ Увеличено количество токенов для аккаунта {account_id}: +{tokens}")
			else:
				logger.warning(f"⚠️ Аккаунт {account_id} не найден")
				raise ValueError(f"Аккаунт с ID {account_id} не найден")
				
		except Exception as e:
			logger.error(f"❌ Ошибка увеличения токенов для аккаунта {account_id}: {e}")
			self.session.rollback()
			raise

	def deactivate(self, account_id: int) -> bool:
		"""Деактивировать аккаунт"""
		try:
			stmt = (
				update(AccountORM)
				.where(AccountORM.id == account_id)
				.values(is_active=False)
			)
			result = self.session.execute(stmt)
			self.session.commit()
			
			if result.rowcount > 0:
				logger.info(f"✅ Аккаунт {account_id} деактивирован")
				return True
			else:
				logger.warning(f"⚠️ Аккаунт {account_id} не найден")
				return False
				
		except Exception as e:
			logger.error(f"❌ Ошибка деактивации аккаунта {account_id}: {e}")
			self.session.rollback()
			return False