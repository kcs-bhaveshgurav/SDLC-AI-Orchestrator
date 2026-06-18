"""RBAC permission matrix."""

PERMISSIONS = {
    "projects:create": "Create projects",
    "projects:read": "View projects",
    "projects:update": "Update projects",
    "projects:delete": "Delete projects",
    "projects:archive": "Archive projects",
    "requirements:create": "Upload requirements",
    "requirements:read": "View requirements",
    "requirements:update": "Update requirements",
    "workflow:generate": "Run AI workflow generation",
    "documents:read": "View generated documents",
    "documents:export": "Export documents",
    "users:manage": "Manage users and roles",
    "audit:read": "View audit logs",
    "settings:manage": "Manage system settings",
}

ROLE_PERMISSIONS: dict[str, list[str]] = {
    "admin": list(PERMISSIONS.keys()),
    "manager": [
        "projects:create",
        "projects:read",
        "projects:update",
        "projects:delete",
        "projects:archive",
        "requirements:create",
        "requirements:read",
        "requirements:update",
        "workflow:generate",
        "documents:read",
        "documents:export",
        "audit:read",
    ],
    "business_analyst": [
        "projects:create",
        "projects:read",
        "projects:update",
        "requirements:create",
        "requirements:read",
        "requirements:update",
        "workflow:generate",
        "documents:read",
        "documents:export",
    ],
    "developer": [
        "projects:read",
        "requirements:read",
        "documents:read",
        "documents:export",
    ],
    "qa": [
        "projects:read",
        "requirements:read",
        "documents:read",
        "documents:export",
        "workflow:generate",
    ],
}


def role_has_permission(role_name: str, permission: str) -> bool:
    return permission in ROLE_PERMISSIONS.get(role_name, [])
