from app.core.exceptions import BusinessRuleViolation

# Marketing User access plan (docs/Marketing-User-Access-Implementation-Plan.md,
# D2-D4): Marketing staff enter marketing leads; they are not part of the sales
# team, so sales records may not name them as a person.
MARKETING_USER_ROLE = "Marketing User"


def refuse_marketing_user(role_name: str | None, as_what: str) -> None:
    """Raise when the person's role is Marketing User.

    The caller looks the role up through its own repository (domains never
    import each other's repositories) and passes the role name in. `as_what`
    completes the sentence "A Marketing User can't be ..." -- e.g. "the owner
    of an Opportunity".
    """
    if role_name == MARKETING_USER_ROLE:
        raise BusinessRuleViolation(f"A Marketing User can't be {as_what}.")
