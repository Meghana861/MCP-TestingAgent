#!/usr/bin/env python3
"""
Sample Flipkart Test Script
Generated for demonstration
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
import pytest
import time

class TestFlipkartFunctionality:
    def setup_method(self):
        self.driver = webdriver.Chrome()
        self.driver.maximize_window()
    
    def test_homepage_load(self):
        """Test Flipkart homepage loading"""
        self.driver.get("https://flipkart.com")
        assert "Flipkart" in self.driver.title
        time.sleep(2)
    
    def teardown_method(self):
        self.driver.quit()

if __name__ == "__main__":
    pytest.main([__file__])
