"""Tests for .env file parser"""

import pytest
from pathlib import Path
from forenv.parser import EnvParser, parse_env_file, dump_env_file
from forenv.models import EnvVar


def test_parse_simple_env():
    """Test parsing simple .env content"""
    content = """
# This is a comment
DATABASE_URL=postgres://localhost:5432/db
API_KEY=abc123
EMPTY_VAR=
"""
    
    vars = EnvParser.parse(content)
    
    assert len(vars) == 3
    assert vars[0].key == "DATABASE_URL"
    assert vars[0].value == "postgres://localhost:5432/db"
    assert vars[1].key == "API_KEY"
    assert vars[1].value == "abc123"
    assert vars[2].key == "EMPTY_VAR"
    assert vars[2].value == ""


def test_parse_quoted_values():
    """Test parsing values with quotes"""
    content = """
STRING_VAR='hello world'
STRING_VAR2="hello world"
ESCAPED_VAR="hello \"world\""
"""
    
    vars = EnvParser.parse(content)
    
    assert vars[0].value == "hello world"
    assert vars[1].value == "hello world"
    assert vars[2].value == 'hello "world"'


def test_parse_invalid_lines():
    """Test parsing invalid lines"""
    content = """
VALID_VAR=value
INVALID_VAR_NO_EQUALS
123INVALID_VAR=value
# Comment only
"""
    
    vars = EnvParser.parse(content)
    
    assert len(vars) == 1
    assert vars[0].key == "VALID_VAR"


def test_dump_env():
    """Test dumping variables to .env format"""
    variables = {
        "SIMPLE_VAR": "simple",
        "QUOTED_VAR": "value with spaces",
        "ESCAPED_VAR": 'value with "quotes"'
    }
    
    content = EnvParser.dump(variables)
    
    assert 'SIMPLE_VAR=simple' in content
    assert 'QUOTED_VAR="value with spaces"' in content
    assert 'ESCAPED_VAR="value with \\"quotes\\""' in content


def test_parse_env_file(tmp_path):
    """Test parsing existing .env file"""
    env_file = tmp_path / ".env"
    env_file.write_text("TEST_VAR=test_value\nANOTHER=123")
    
    vars = parse_env_file(env_file)
    
    assert len(vars) == 2
    assert vars[0].key == "TEST_VAR"
    assert vars[1].key == "ANOTHER"