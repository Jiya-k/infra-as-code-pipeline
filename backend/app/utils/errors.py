from werkzeug.exceptions import BadRequest, Conflict, NotFound, Unauthorized


class APIError(Exception):
    def __init__(self, message, status_code=400, error_code="bad_request"):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code


def bad_request(message):
    return APIError(message, 400, "bad_request")


def unauthorized(message="Unauthorized"):
    return APIError(message, 401, "unauthorized")


def forbidden(message="Forbidden"):
    return APIError(message, 403, "forbidden")


def not_found(message="Resource not found"):
    return APIError(message, 404, "not_found")


def conflict(message="Conflict"):
    return APIError(message, 409, "conflict")
