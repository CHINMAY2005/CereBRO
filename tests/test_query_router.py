"""
Tests for the keyword-based intent router and site extractor.
"""
import pytest
from app.tools.query_router import classify_intent, extract_site


# ── classify_intent ─────────────────────────────────────────────────────────

class TestClassifyIntentMath:
    def test_basic_addition(self):
        assert classify_intent("what is 5 plus 3") == "math"

    def test_multiplication(self):
        assert classify_intent("calculate 12 times 4") == "math"

    def test_division(self):
        assert classify_intent("10 divided by 2") == "math"

    def test_sqrt(self):
        assert classify_intent("sqrt of 144") == "math"

    def test_percentage(self):
        assert classify_intent("20 percent of 500") == "math"


class TestClassifyIntentWeb:
    def test_current_events(self):
        assert classify_intent("what are the current events in India") == "web"

    def test_news_query(self):
        assert classify_intent("latest news about AI") == "web"

    def test_weather(self):
        assert classify_intent("weather in New York") == "web"

    def test_who_is_pm(self):
        assert classify_intent("who is the prime minister of India") == "web"

    def test_stock_price(self):
        assert classify_intent("price of Bitcoin today") == "web"

    def test_year_trigger(self):
        assert classify_intent("best movies of 2025") == "web"

    def test_who_is(self):
        assert classify_intent("who is Elon Musk") == "web"


class TestClassifyIntentSystem:
    def test_open_youtube(self):
        assert classify_intent("open youtube") == "system"

    def test_launch_chrome(self):
        assert classify_intent("launch chrome") == "system"

    def test_start_notepad(self):
        assert classify_intent("start notepad") == "system"

    def test_screenshot(self):
        assert classify_intent("take a screenshot") == "system"

    def test_system_info(self):
        assert classify_intent("show system info") == "system"

    def test_cpu_usage(self):
        assert classify_intent("how much cpu is being used") == "system"

    def test_battery(self):
        assert classify_intent("check battery status") == "system"


class TestClassifyIntentGeneral:
    def test_general_question(self):
        assert classify_intent("explain how recursion works") == "general"

    def test_greeting(self):
        assert classify_intent("hello, how are you?") == "general"

    def test_coding_question(self):
        assert classify_intent("write a Python function to sort a list") == "general"


class TestClassifyIntentEdgeCases:
    def test_telegram_does_not_match_ram(self):
        """'telegram' should NOT trigger system intent via 'ram' substring."""
        assert classify_intent("tell me about telegram features") != "system"

    def test_case_insensitive(self):
        assert classify_intent("OPEN YouTube") == "system"

    def test_empty_string(self):
        result = classify_intent("")
        assert result == "general"


# ── extract_site ────────────────────────────────────────────────────────────

class TestExtractSite:
    def test_youtube(self):
        assert extract_site("open youtube") == "https://www.youtube.com"

    def test_google(self):
        url = extract_site("open google")
        assert url is not None
        assert "google" in url

    def test_instagram(self):
        assert extract_site("open instagram") == "https://www.instagram.com"

    def test_generic_domain(self):
        url = extract_site("open example.com")
        assert url is not None
        assert "example.com" in url

    def test_no_site_found(self):
        assert extract_site("hello world") is None

    def test_play_store_matches_before_play(self):
        """'play store' should match the multi-word entry, not just 'play'."""
        url = extract_site("open play store")
        assert url == "https://play.google.com/store"
