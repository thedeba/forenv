"""Tests for environment loader"""

import os
import pytest
from pathlib import Path
from forenv.loader import EnvLoader, load_env, get_env, set_env, has_env


def test_env_loader(tmp_path):
    """Test basic environment loading"""
    env_file = tmp_path / ".env"
    env_file.write_text("TEST_VAR=test_value\nANOTHER_VAR=123")
    
    loader = EnvLoader(env_file)
    result = loader.load()
    
    assert result is True
    assert loader.get("TEST_VAR") == "test_value"
    assert loader.get("ANOTHER_VAR") == "123"


def test_override_behavior(tmp_path):
    """Test override behavior"""
    os.environ["EXISTING_VAR"] = "original"
    
    env_file = tmp_path / ".env"
    env_file.write_text("EXISTING_VAR=new_value")
    
    loader = EnvLoader(env_file)
    
    # Without override
    loader.load(override=False)
    assert loader.get("EXISTING_VAR") == "original"
    
    # With override
    loader.load(override=True)
    assert loader.get("EXISTING_VAR") == "new_value"


def test_required_variables(tmp_path):
    """Test required variables validation"""
    env_file = tmp_path / ".env"
    env_file.write_text("TEST_VAR=test_value")
    
    loader = EnvLoader(env_file)
    
    # Should pass with all required vars present
    result = loader.load(required_vars=["TEST_VAR"])
    assert result is True
    
    # Should fail with missing required var
    with pytest.raises(Exception):
        loader.load(required_vars=["TEST_VAR", "MISSING_VAR"])


def test_set_and_has():
    """Test setting and checking variables"""
    set_env("NEW_VAR", "new_value")
    assert has_env("NEW_VAR") is True
    assert get_env("NEW_VAR") == "new_value"