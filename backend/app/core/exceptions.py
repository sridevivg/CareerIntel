"""
Custom exception classes for the application.
Provides a consistent error hierarchy that maps cleanly to HTTP status codes.
"""
from fastapi import HTTPException, status


class AppException(HTTPException):
    """Base application exception."""
    def __init__(self, status_code: int, message: str, detail: str = ""):
        super().__init__(status_code=status_code, detail={"message": message, "detail": detail})


class NotFoundError(AppException):
    def __init__(self, resource: str = "Resource", resource_id: str = ""):
        detail = f"ID: {resource_id}" if resource_id else ""
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            message=f"{resource} not found.",
            detail=detail,
        )


class ForbiddenError(AppException):
    def __init__(self, message: str = "You do not have permission to access this resource."):
        super().__init__(status_code=status.HTTP_403_FORBIDDEN, message=message)


class UnauthorizedError(AppException):
    def __init__(self, message: str = "Authentication required."):
        super().__init__(status_code=status.HTTP_401_UNAUTHORIZED, message=message)


class ConflictError(AppException):
    def __init__(self, message: str = "Resource already exists."):
        super().__init__(status_code=status.HTTP_409_CONFLICT, message=message)


class ValidationError(AppException):
    def __init__(self, message: str = "Validation failed.", detail: str = ""):
        super().__init__(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, message=message, detail=detail)


class FileTooLargeError(AppException):
    def __init__(self, max_mb: int = 10):
        super().__init__(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            message=f"File exceeds maximum allowed size of {max_mb} MB.",
        )


class UnsupportedFileTypeError(AppException):
    def __init__(self, allowed: str = "PDF, DOCX"):
        super().__init__(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            message=f"Unsupported file type. Allowed types: {allowed}.",
        )


class AIServiceError(AppException):
    def __init__(self, message: str = "AI service error.", detail: str = ""):
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            message=message,
            detail=detail,
        )


class AINotConfiguredError(AppException):
    def __init__(self):
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            message="AI features are not configured. Please add a GEMINI_API_KEY to your .env file.",
        )


class DatabaseError(AppException):
    def __init__(self, message: str = "A database error occurred."):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            message=message,
        )
