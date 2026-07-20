"""Tests for utility modules: config, errors, helpers."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

import pytest

from app.utils.helpers import new_id, utcnow
from app.utils.errors import (
    AppError,
    NotFoundError,
    ValidationError,
    ExternalServiceError,
)
from app.utils.config import Settings


class TestHelpers:
    def test_new_id_is_uuid(self):
        result = new_id()
        parsed = uuid.UUID(result)
        assert str(parsed) == result

    def test_new_id_unique(self):
        ids = {new_id() for _ in range(100)}
        assert len(ids) == 100

    def test_utcnow_is_aware(self):
        now = utcnow()
        assert now.tzinfo is not None

    def test_utcnow_returns_recent(self):
        now = utcnow()
        assert now.year >= 2024


class TestErrors:
    def test_app_error_defaults(self):
        err = AppError()
        assert err.status_code == 500
        assert err.detail == "Internal server error"

    def test_app_error_custom(self):
        err = AppError(status_code=418, detail="I'm a teapot")
        assert err.status_code == 418
        assert err.detail == "I'm a teapot"

    def test_not_found_error(self):
        err = NotFoundError("Widget not found")
        assert err.status_code == 404
        assert err.detail == "Widget not found"

    def test_validation_error(self):
        err = ValidationError("Bad input")
        assert err.status_code == 422

    def test_external_service_error(self):
        err = ExternalServiceError("Timeout")
        assert err.status_code == 502

    def test_errors_inherit_from_app_error(self):
        assert issubclass(NotFoundError, AppError)
        assert issubclass(ValidationError, AppError)
        assert issubclass(ExternalServiceError, AppError)


class TestConfig:
    def test_default_settings(self):
        s = Settings()
        assert s.app_name == "Visa Assistant API"
        assert s.debug is False
        assert "localhost" in str(s.cors_origins)

    def test_settings_model_config(self):
        s = Settings()
        assert s.model_config.get("extra") == "ignore"
