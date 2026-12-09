class UserFacingError(Exception):
    """An error whose message can be shown to the Discord user as is."""


class BackendError(UserFacingError):
    """The price API did not answer usefully."""
