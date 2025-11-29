from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models import EmailMessage
from backend.app.schemas.email import EmailMessageSchema


def unfuck_mail(
        db: AsyncSession,
        email: EmailMessage
) -> EmailMessageSchema:
    ...
