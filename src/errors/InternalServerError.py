class InternalServerError(Exception):
    def __init__(self, message: str) -> None:
        self.message = message
        self.name = 'InternalServerError'
        self.status_code = 500
