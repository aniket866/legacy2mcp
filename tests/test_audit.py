from __future__ import annotations

import builtins

import pytest

from legacy2mcp.security.audit import AuditLogger, AuditWriteError


def test_filesystem_error_is_replaced_with_safe_audit_write_error(tmp_path, monkeypatch):
    logger = AuditLogger(str(tmp_path / "audit.log"))
    real_open = builtins.open

    def fail_open(path, *args, **kwargs):
        if path == logger.path:
            raise OSError("Permission denied: /secret/audit.log")
        return real_open(path, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", fail_open)

    with pytest.raises(AuditWriteError) as caught:
        logger._write({"event": "tool_call_start"})

    assert str(caught.value) == "Audit log write failed."
    assert "/secret/audit.log" not in str(caught.value)
    assert caught.value.__cause__ is not None
