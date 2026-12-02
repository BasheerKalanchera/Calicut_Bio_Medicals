from fastapi import Depends, Header, Request
from sqlalchemy.orm import Session

from app.core.exceptions import AuthenticationError, AuthorizationError, UserNotFoundError
from app.core.security import decode_jwt, extract_user_id
from app.core.user_rules import MARKETING_USER_ROLE
from app.db.session import get_db, set_rls_context
from app.domains.organization.models import UserProfile


def get_current_user(
    authorization: str | None = Header(None),
    db: Session = Depends(get_db),
) -> UserProfile:
    if not authorization:
        raise AuthenticationError("Authorization header required")

    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise AuthenticationError("Invalid authentication scheme")

    payload = decode_jwt(token)
    user_id = extract_user_id(payload)

    user = db.get(UserProfile, user_id)
    if not user:
        raise UserNotFoundError(f"User {user_id} not found")
    if not user.is_active:
        raise UserNotFoundError("User account is inactive")

    set_rls_context(db, user)
    return user


# Marketing User access plan D6: a Marketing User reaches only Marketing data.
# The rule is a check in the server, on each group of addresses (main.py's
# _register_routers), not a database access rule. Health, auth, marketing-leads
# and notifications carry neither dependency below, so a Marketing User keeps
# them. Every other group carries block_marketing_user; the three groups that
# also hold the lists the New Marketing Lead form reads (master data and
# users, accounts, products) carry the "except" version instead.
_MARKETING_USER_REFUSAL = "A Marketing User can only use Marketing Leads."
API_PREFIX = "/api/v1"

# The read-only calls MarketingLeadCreateModal makes: hospital search, product
# list (the server already strips prices for this role), lead sources, SBUs and
# the people a lead can be assigned to.
MARKETING_USER_ALLOWED_GETS = frozenset(
    {
        "/accounts",
        "/products",
        "/users",
        "/master-data/sbus",
        "/master-data/lead-sources",
    }
)


def block_marketing_user(current_user: UserProfile = Depends(get_current_user)) -> None:
    if current_user.role.role_name == MARKETING_USER_ROLE:
        raise AuthorizationError(_MARKETING_USER_REFUSAL)


def block_marketing_user_except_lead_form_lists(
    request: Request,
    current_user: UserProfile = Depends(get_current_user),
) -> None:
    if current_user.role.role_name != MARKETING_USER_ROLE:
        return
    path = request.url.path.removeprefix(API_PREFIX).rstrip("/")
    if request.method == "GET" and path in MARKETING_USER_ALLOWED_GETS:
        return
    raise AuthorizationError(_MARKETING_USER_REFUSAL)
