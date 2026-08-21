class ServiceError(Exception):
    pass


class NotFoundError(ServiceError):
    pass


class ConflictError(ServiceError):
    pass


class AuthenticationError(ServiceError):
    pass


class InsufficientInventoryError(ServiceError):
    pass


class LockerUnavailableError(ServiceError):
    pass
