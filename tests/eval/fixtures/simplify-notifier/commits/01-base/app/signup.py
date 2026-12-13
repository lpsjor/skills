from __future__ import annotations

from notify.facade import NotifierFacade


def handle_signup(facade: NotifierFacade, email: str) -> None:
    facade.notify(email, "Welcome", "Thanks for signing up")
