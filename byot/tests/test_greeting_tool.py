"""
Test suite for the Simple Greeting Tool
"""

import frappe
import unittest
from frappe_assistant_core.core.tool_registry import get_tool_registry


class TestSimpleGreetingTool(unittest.TestCase):
    """Test the simple greeting tool functionality"""
    
    def setUp(self):
        """Set up test environment"""
        self.registry = get_tool_registry()
        self.tool_name = "simple_greeting"
    
    def test_tool_discovery(self):
        """Test that the tool is discovered correctly"""
        tools = self.registry.get_all_tools()
        self.assertIn(self.tool_name, tools)
        
        tool = self.registry.get_tool(self.tool_name)
        self.assertIsNotNone(tool)
        self.assertEqual(tool.source_app, "byot")
        self.assertEqual(tool.category, "BYOT Examples")
    
    def test_basic_greeting(self):
        """Test basic greeting generation"""
        tool = self.registry.get_tool(self.tool_name)
        
        result = tool.execute({
            "name": "John Doe"
        })
        
        self.assertTrue(result.get("success"))
        self.assertIn("result", result)
        self.assertIn("greeting", result["result"])
        self.assertIn("John Doe", result["result"]["greeting"])
    
    def test_greeting_types(self):
        """Test different greeting types"""
        tool = self.registry.get_tool(self.tool_name)
        
        greeting_types = ["hello", "goodbye", "welcome", "thanks"]
        
        for greeting_type in greeting_types:
            result = tool.execute({
                "name": "Jane Smith",
                "greeting_type": greeting_type
            })
            
            self.assertTrue(result.get("success"))
            self.assertEqual(result["result"]["type"], greeting_type)
    
    def test_language_support(self):
        """Test greeting in different languages"""
        tool = self.registry.get_tool(self.tool_name)
        
        languages = ["en", "es", "fr", "de"]
        
        for language in languages:
            result = tool.execute({
                "name": "Test User",
                "greeting_type": "hello",
                "language": language
            })
            
            self.assertTrue(result.get("success"))
            self.assertEqual(result["result"]["language"], language)
    
    def test_options(self):
        """Test greeting options"""
        tool = self.registry.get_tool(self.tool_name)
        
        # Test uppercase option
        result = tool.execute({
            "name": "Bob",
            "options": {
                "uppercase": True
            }
        })
        
        self.assertTrue(result.get("success"))
        self.assertEqual(result["result"]["greeting"], result["result"]["greeting"].upper())
        
        # Test emoji option
        result = tool.execute({
            "name": "Alice",
            "options": {
                "include_emoji": True
            }
        })
        
        self.assertTrue(result.get("success"))
        # Check if greeting contains common emoji characters
        self.assertTrue(any(char in result["result"]["greeting"] for char in ["👋", "😊", "🎉", "🙏"]))
    
    def test_validation_errors(self):
        """Test input validation"""
        tool = self.registry.get_tool(self.tool_name)
        
        # Test missing required field
        result = tool.execute({})
        self.assertFalse(result.get("success"))
        
        # Test empty name
        result = tool.execute({"name": ""})
        self.assertFalse(result.get("success"))
    
    def test_configuration_hierarchy(self):
        """Test configuration hierarchy works"""
        tool = self.registry.get_tool(self.tool_name)
        config = tool.get_config()
        
        # Should include all configuration levels
        self.assertIn("greeting_style", config)
        self.assertIn("include_time", config)
        self.assertIn("max_name_length", config)
        self.assertIn("default_language", config)
        
        # Check if app-level override works (we set max_name_length to 100 in hooks)
        self.assertEqual(config.get("max_name_length"), 100)


if __name__ == "__main__":
    unittest.main()