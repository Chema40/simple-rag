class AppError(Exception):
    """Base application error."""


class NotEnoughContextError(AppError):
    """Raised when the retrieved context is insufficient to answer."""


class IngestionError(AppError):
    """Raised when document ingestion fails."""
