
class FailedCriticalDependencyError(Exception):
    def __init__(self, message: str, dependency: str | None = None) -> None:
        super().__init__(message)
        self.dependency = dependency
