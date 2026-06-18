import pytest

from app.core.security import create_access_token, create_refresh_token, decode_token, get_password_hash, verify_password
from app.core.sanitizer import sanitize_dict, sanitize_text
from app.core.permissions import PERMISSIONS, ROLE_PERMISSIONS, role_has_permission


def test_password_hash_and_verify():
    hashed = get_password_hash("my-secure-password")
    assert verify_password("my-secure-password", hashed)
    assert not verify_password("wrong-password", hashed)


def test_jwt_tokens():
    access = create_access_token("user-123", {"role": "admin"})
    refresh = create_refresh_token("user-123")
    access_payload = decode_token(access)
    refresh_payload = decode_token(refresh)
    assert access_payload["sub"] == "user-123"
    assert access_payload["type"] == "access"
    assert refresh_payload["type"] == "refresh"


def test_sanitize_text_strips_html():
    result = sanitize_text("<script>alert('xss')</script>Hello")
    assert "<script>" not in result
    assert "Hello" in result


def test_sanitize_dict():
    result = sanitize_dict({"name": "<b>Test</b>", "count": 5})
    assert "<b>" not in result["name"]
    assert result["count"] == 5


def test_all_roles_have_permissions():
    for role, perms in ROLE_PERMISSIONS.items():
        assert len(perms) > 0
        for perm in perms:
            assert perm in PERMISSIONS


def test_qa_role_permissions():
    assert role_has_permission("qa", "workflow:generate")
    assert not role_has_permission("qa", "projects:delete")


def test_developer_read_only():
    assert role_has_permission("developer", "documents:read")
    assert not role_has_permission("developer", "workflow:generate")


def test_manager_permissions():
    assert role_has_permission("manager", "projects:archive")
    assert role_has_permission("manager", "audit:read")
