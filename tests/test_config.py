# Standard library imports
import importlib.util
from pathlib import Path

# Third party imports
import pytest

# Reader imports
from src.config import get_bool_env_var


def test_get_bool_env_var_empty_string_uses_default(monkeypatch):
    monkeypatch.setenv("TEST_BOOL_FLAG", "")
    assert get_bool_env_var("TEST_BOOL_FLAG", False) is False
    assert get_bool_env_var("TEST_BOOL_FLAG", True) is True


def test_get_bool_env_var_whitespace_uses_default(monkeypatch):
    monkeypatch.setenv("TEST_BOOL_FLAG", "   ")
    assert get_bool_env_var("TEST_BOOL_FLAG", False) is False
    assert get_bool_env_var("TEST_BOOL_FLAG", True) is True


def test_get_bool_env_var_unset_and_valid_values(monkeypatch):
    monkeypatch.delenv("TEST_BOOL_FLAG", raising=False)
    assert get_bool_env_var("TEST_BOOL_FLAG", False) is False
    assert get_bool_env_var("TEST_BOOL_FLAG", True) is True
    assert get_bool_env_var("TEST_BOOL_FLAG", "false") is False
    assert get_bool_env_var("TEST_BOOL_FLAG", "true") is True
    assert get_bool_env_var("TEST_BOOL_FLAG", " false ") is False
    assert get_bool_env_var("TEST_BOOL_FLAG", " true ") is True

    for truthy in ("true", "True", "1", "yes", " true "):
        monkeypatch.setenv("TEST_BOOL_FLAG", truthy)
        assert get_bool_env_var("TEST_BOOL_FLAG", False) is True

    for falsy in ("false", "False", "0", "no", " false "):
        monkeypatch.setenv("TEST_BOOL_FLAG", falsy)
        assert get_bool_env_var("TEST_BOOL_FLAG", True) is False


def test_get_bool_env_var_invalid_non_empty_value_raises(monkeypatch):
    monkeypatch.setenv("TEST_BOOL_FLAG", "not-a-bool")
    with pytest.raises(ValueError):
        get_bool_env_var("TEST_BOOL_FLAG", False)


def test_config_import_succeeds_with_empty_workflow_secret_flags(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("EXPORT_PATH", str(tmp_path / "exports"))
    for key in (
        "ALLOW_BIND_ZIP_FILTER",
        "ENABLE_HDX_EXPORTS",
        "ENABLE_POLYGON_STATISTICS_ENDPOINTS",
    ):
        monkeypatch.setenv(key, "")

    config_path = Path(__file__).resolve().parent.parent / "src" / "config.py"
    spec = importlib.util.spec_from_file_location("_test_config_isolated", config_path)
    module = importlib.util.module_from_spec(spec)
    assert spec is not None and spec.loader is not None
    spec.loader.exec_module(module)

    assert module.ALLOW_BIND_ZIP_FILTER is False
    assert module.ENABLE_HDX_EXPORTS is False
    assert module.ENABLE_POLYGON_STATISTICS_ENDPOINTS is False


def test_get_bool_env_var_empty_string_with_whitespace_string_default(monkeypatch):
    monkeypatch.setenv("TEST_BOOL_FLAG", "")
    assert get_bool_env_var("TEST_BOOL_FLAG", " true ") is True
    assert get_bool_env_var("TEST_BOOL_FLAG", " false ") is False
