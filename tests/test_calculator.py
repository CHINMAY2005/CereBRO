"""
Tests for the calculator tool.
"""
import pytest
from app.tools.calculator import is_math_query, calculate


class TestIsMathQuery:
    def test_addition(self):
        assert is_math_query("5 plus 3") is True

    def test_multiplication(self):
        assert is_math_query("12 times 4") is True

    def test_division(self):
        assert is_math_query("10 divided by 2") is True

    def test_not_math(self):
        assert is_math_query("hello world") is False

    def test_general_question(self):
        assert is_math_query("what is python") is False


class TestCalculate:
    def test_basic_addition(self):
        result = calculate("5 plus 3")
        assert "8" in result

    def test_basic_multiplication(self):
        result = calculate("12 times 4")
        assert "48" in result

    def test_subtraction(self):
        result = calculate("10 minus 3")
        assert "7" in result

    def test_invalid_expression(self):
        result = calculate("what is love")
        # Should not crash, returns some response
        assert isinstance(result, str)
