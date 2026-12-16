from __future__ import annotations

import base64
import json
import os
from dataclasses import dataclass
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


class AuthenticationBackendUnavailable(RuntimeError):
    """ZITADEL could not answer an authentication request."""


@dataclass(frozen=True)
class IntrospectionResult:
    subject_id: str
    subject_type: str
    scopes: list[str]
    expires_at: str | None
    project_roles: list[str] | None = None


class ZitadelClient:
    def __init__(
        self,
        base_url: str,
        client_id: str,
        client_secret: str,
        timeout: float = 5.0,
        opener: Callable[..., Any] = urlopen,
    ):
        self.introspection_url = f"{base_url.rstrip('/')}/oauth/v2/introspect"
        self.client_id = client_id
        self.client_secret = client_secret
        self.timeout = timeout
        self.opener = opener

    def authorization_url(self, issuer: str, client_id: str, redirect_uri: str, state: str) -> str:
        return f"{issuer.rstrip('/')}/oauth/v2/authorize?{urlencode({
            'client_id': client_id,
            'redirect_uri': redirect_uri,
            'response_type': 'code',
            'scope': 'openid profile email urn:zitadel:iam:org:project:role:user:write',
            'state': state,
        })}"

    def exchange_code(self, issuer: str, code: str, redirect_uri: str) -> dict[str, Any]:
        if not self.client_id or not self.client_secret:
            raise AuthenticationBackendUnavailable("ZITADEL client credentials are not configured")
        basic = base64.b64encode(
            f"{self.client_id}:{self.client_secret}".encode("utf-8")
        ).decode("ascii")
        request = Request(
            f"{issuer.rstrip('/')}/oauth/v2/token",
            data=urlencode({
                "grant_type": "authorization_code",
                "code": code,
                "redirect_uri": redirect_uri,
            }).encode("ascii"),
            headers={
                "Accept": "application/json",
                "Content-Type": "application/x-www-form-urlencoded",
                "Authorization": f"Basic {basic}",
            },
            method="POST",
        )
        try:
            with self.opener(request, timeout=self.timeout) as response:
                status = response.getcode()
                body = json.loads(response.read().decode("utf-8"))
        except (HTTPError, URLError, TimeoutError, OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise AuthenticationBackendUnavailable("ZITADEL token exchange failed") from exc
        if status >= 500:
            raise AuthenticationBackendUnavailable("ZITADEL token exchange failed")
        if status != 200 or not isinstance(body, dict) or not isinstance(body.get("access_token"), str):
            raise AuthenticationBackendUnavailable("ZITADEL token exchange failed")
        return body

    def introspect(self, credential: str) -> IntrospectionResult | None:
        if not self.client_id or not self.client_secret:
            raise AuthenticationBackendUnavailable("ZITADEL client credentials are not configured")
        basic = base64.b64encode(
            f"{self.client_id}:{self.client_secret}".encode("utf-8")
        ).decode("ascii")
        request = Request(
            self.introspection_url,
            data=urlencode({"token": credential, "token_type_hint": "access_token"}).encode("ascii"),
            headers={
                "Accept": "application/json",
                "Content-Type": "application/x-www-form-urlencoded",
                "Authorization": f"Basic {basic}",
            },
            method="POST",
        )
        try:
            with self.opener(request, timeout=self.timeout) as response:
                status = response.getcode()
                body = json.loads(response.read().decode("utf-8"))
        except (HTTPError, URLError, TimeoutError, OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise AuthenticationBackendUnavailable("ZITADEL introspection failed") from exc
        if status >= 500:
            raise AuthenticationBackendUnavailable("ZITADEL introspection failed")
        if status != 200 or not isinstance(body, dict):
            return None
        if (
            body.get("active") is not True
            or not isinstance(body.get("sub"), str)
            or body.get("token_type", "Bearer") != "Bearer"
        ):
            return None
        scopes = body.get("scope", "")
        if isinstance(scopes, str):
            scope_list = [scope for scope in scopes.split() if scope]
        elif isinstance(scopes, list) and all(isinstance(scope, str) for scope in scopes):
            scope_list = scopes
        else:
            scope_list = []
        project_roles = body.get("urn:zitadel:iam:org:project:roles")
        assigned_roles = []
        if isinstance(project_roles, dict):
            for role, organizations in project_roles.items():
                if (
                    isinstance(role, str)
                    and isinstance(organizations, dict)
                    and any(
                        isinstance(org_id, str)
                        and org_id
                        and isinstance(domain, str)
                        and domain
                        for org_id, domain in organizations.items()
                    )
                ):
                    assigned_roles.append(role)
        return IntrospectionResult(
            subject_id=body["sub"],
            subject_type="USER" if isinstance(body.get("username"), str) else "SERVICE",
            scopes=scope_list,
            expires_at=str(body["exp"]) if isinstance(body.get("exp"), (int, float)) else body.get("exp") if isinstance(body.get("exp"), str) else None,
            project_roles=assigned_roles,
        )


def create_client() -> ZitadelClient:
    return ZitadelClient(
        os.environ.get("ZITADEL_URL", "http://zitadel:8080"),
        os.environ.get("ZITADEL_CLIENT_ID", ""),
        os.environ.get("ZITADEL_CLIENT_SECRET", ""),
    )


def authorize(
    client: ZitadelClient,
    credential: str | None,
    resource: Any,
    action: Any,
    context: Any,
    request_id: str,
) -> tuple[int, dict[str, Any]]:
    if not credential:
        return 401, _error("AUTHENTICATION_FAILED", "authentication required", request_id)
    if not isinstance(resource, str) or not resource or not isinstance(action, str) or not action:
        return 400, _error("INVALID_REQUEST", "resource and action are required", request_id)
    if context is not None and not isinstance(context, dict):
        return 400, _error("INVALID_REQUEST", "context must be an object", request_id)

    principal = client.introspect(credential)
    if principal is None:
        return 401, _error("AUTHENTICATION_FAILED", "authentication failed", request_id)
    resource_type = resource.split(":", 1)[0]
    required_scope = f"{resource_type}:{action}"
    role_permission = required_scope == "user:write" and "user:write" in (principal.project_roles or [])
    allowed = (
        required_scope in principal.scopes
        or f"*:{action}" in principal.scopes
        or "*" in principal.scopes
        or role_permission
    )
    if not allowed:
        return 200, {"allowed": False, "request_id": request_id}
    return 200, {
        "allowed": True,
        "principal": {
            "subject_id": principal.subject_id,
            "subject_type": principal.subject_type,
            "scopes": principal.scopes,
            **({"expires_at": principal.expires_at} if principal.expires_at else {}),
        },
        "request_id": request_id,
    }


def _error(code: str, message: str, request_id: str) -> dict[str, str]:
    return {"code": code, "message": message, "request_id": request_id}
