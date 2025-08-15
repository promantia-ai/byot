"""
Simple Greeting Tool - A demonstration tool for BYOT app
This tool shows how to create custom tools for Frappe Assistant Core
"""

import frappe
from frappe import _
from typing import Dict, Any
from datetime import datetime
from frappe_assistant_core.core.base_tool import BaseTool


class SimpleGreetingTool(BaseTool):
    
    def __init__(self):
        super().__init__()
        self.name = "simple_greeting"
        self.description = self._get_description()
        self.category = "BYOT Examples"
        self.source_app = "byot"
        
        # No external dependencies for this simple tool
        self.dependencies = []
        
        # No special permissions required
        self.requires_permission = None
        
        # Default configuration
        self.default_config = {
            "greeting_style": "friendly",  # Options: formal, friendly, casual
            "include_time": True,
            "max_name_length": 50,
            "default_language": "en"
        }
        
        # Input schema for validation
        self.inputSchema = {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "The name of the person to greet",
                    "minLength": 1,
                    "maxLength": 50
                },
                "greeting_type": {
                    "type": "string",
                    "enum": ["hello", "goodbye", "welcome", "thanks"],
                    "description": "Type of greeting to generate",
                    "default": "hello"
                },
                "language": {
                    "type": "string",
                    "enum": ["en", "es", "fr", "de"],
                    "description": "Language for the greeting",
                    "default": "en"
                },
                "options": {
                    "type": "object",
                    "properties": {
                        "include_emoji": {
                            "type": "boolean",
                            "default": False,
                            "description": "Include emojis in the greeting"
                        },
                        "uppercase": {
                            "type": "boolean",
                            "default": False,
                            "description": "Return greeting in uppercase"
                        }
                    },
                    "description": "Additional greeting options"
                }
            },
            "required": ["name"]
        }
    
    def _get_description(self) -> str:
        """Get rich formatted tool description"""
        return """Generate personalized greetings with various styles and languages.

👋 **GREETING TYPES:**
• Hello - Standard greeting
• Goodbye - Farewell message
• Welcome - Welcome message
• Thanks - Thank you message

🌍 **LANGUAGES:**
• English (en)
• Spanish (es)
• French (fr)
• German (de)

⚙️ **OPTIONS:**
• Include emojis for fun greetings
• Uppercase for emphasis
• Time-aware greetings (configurable)

🎨 **GREETING STYLES:**
• Formal - Professional tone
• Friendly - Warm and welcoming
• Casual - Relaxed and informal"""
    
    def execute(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the greeting tool"""
        name = arguments.get("name", "").strip()
        greeting_type = arguments.get("greeting_type", "hello")
        language = arguments.get("language", "en")
        options = arguments.get("options", {})
        
        # Get effective configuration
        config = self.get_config()
        
        try:
            # Validate name length
            max_length = config.get("max_name_length", 50)
            if len(name) > max_length:
                return {
                    "success": False,
                    "error": f"Name exceeds maximum length of {max_length} characters"
                }
            
            # Generate greeting based on type and language
            greeting = self._generate_greeting(
                name, greeting_type, language, options, config
            )
            
            # Apply options
            if options.get("uppercase", False):
                greeting = greeting.upper()
            
            # Create result
            result = {
                "greeting": greeting,
                "name": name,
                "type": greeting_type,
                "language": language,
                "timestamp": datetime.now().isoformat()
            }
            
            # Add metadata
            result["metadata"] = {
                "greeting_style": config.get("greeting_style", "friendly"),
                "options_applied": options,
                "character_count": len(greeting)
            }
            
            return {
                "success": True,
                "result": result
            }
            
        except Exception as e:
            frappe.log_error(
                title=_("Simple Greeting Tool Error"),
                message=f"Error generating greeting: {str(e)}"
            )
            
            return {
                "success": False,
                "error": str(e)
            }
    
    def _generate_greeting(self, name: str, greeting_type: str, 
                         language: str, options: Dict, config: Dict) -> str:
        """Generate the actual greeting message"""
        # Get greeting style from config
        style = config.get("greeting_style", "friendly")
        include_time = config.get("include_time", True)
        include_emoji = options.get("include_emoji", False)
        
        # Time-based greeting modifier
        time_modifier = ""
        if include_time and greeting_type == "hello":
            hour = datetime.now().hour
            if hour < 12:
                time_modifier = "morning"
            elif hour < 17:
                time_modifier = "afternoon"
            else:
                time_modifier = "evening"
        
        # Greeting templates by language and type
        greetings = {
            "en": {
                "hello": {
                    "formal": f"Good {time_modifier or 'day'}, {name}.",
                    "friendly": f"Hi {name}! {f'Good {time_modifier}!' if time_modifier else 'How are you?'}",
                    "casual": f"Hey {name}! {f'Good {time_modifier}!' if time_modifier else 'What' + chr(39) + 's up?'}"
                },
                "goodbye": {
                    "formal": f"Goodbye, {name}. Have a pleasant day.",
                    "friendly": f"See you later, {name}! Take care!",
                    "casual": f"Catch you later, {name}!"
                },
                "welcome": {
                    "formal": f"Welcome, {name}. We are pleased to have you here.",
                    "friendly": f"Welcome {name}! Great to have you here!",
                    "casual": f"Welcome aboard, {name}!"
                },
                "thanks": {
                    "formal": f"Thank you, {name}. Your contribution is appreciated.",
                    "friendly": f"Thanks {name}! You're awesome!",
                    "casual": f"Thanks {name}, you rock!"
                }
            },
            "es": {
                "hello": {
                    "formal": f"Buenos días, {name}." if include_time and time_modifier == "morning" else f"Buenos tardes, {name}." if include_time and time_modifier == "afternoon" else f"Buenos noches, {name}." if include_time and time_modifier == "evening" else f"Hola, {name}.",
                    "friendly": f"¡Hola {name}! ¿Cómo estás?",
                    "casual": f"¡Ey {name}! ¿Qué tal?"
                },
                "goodbye": {
                    "formal": f"Adiós, {name}. Que tenga un buen día.",
                    "friendly": f"¡Hasta luego, {name}! ¡Cuídate!",
                    "casual": f"¡Nos vemos, {name}!"
                },
                "welcome": {
                    "formal": f"Bienvenido/a, {name}. Es un placer tenerle aquí.",
                    "friendly": f"¡Bienvenido/a {name}! ¡Qué alegría tenerte aquí!",
                    "casual": f"¡Bienvenido/a a bordo, {name}!"
                },
                "thanks": {
                    "formal": f"Gracias, {name}. Su contribución es apreciada.",
                    "friendly": f"¡Gracias {name}! ¡Eres genial!",
                    "casual": f"¡Gracias {name}, eres lo máximo!"
                }
            },
            "fr": {
                "hello": {
                    "formal": f"Bonjour, {name}.",
                    "friendly": f"Salut {name}! Comment ça va?",
                    "casual": f"Coucou {name}!"
                },
                "goodbye": {
                    "formal": f"Au revoir, {name}. Bonne journée.",
                    "friendly": f"À bientôt, {name}! Prends soin de toi!",
                    "casual": f"À plus, {name}!"
                },
                "welcome": {
                    "formal": f"Bienvenue, {name}. Nous sommes ravis de vous avoir ici.",
                    "friendly": f"Bienvenue {name}! Content de t'avoir ici!",
                    "casual": f"Bienvenue à bord, {name}!"
                },
                "thanks": {
                    "formal": f"Merci, {name}. Votre contribution est appréciée.",
                    "friendly": f"Merci {name}! Tu es super!",
                    "casual": f"Merci {name}, t'es génial!"
                }
            },
            "de": {
                "hello": {
                    "formal": f"Guten Tag, {name}.",
                    "friendly": f"Hallo {name}! Wie geht es dir?",
                    "casual": f"Hey {name}! Was geht?"
                },
                "goodbye": {
                    "formal": f"Auf Wiedersehen, {name}. Schönen Tag noch.",
                    "friendly": f"Bis später, {name}! Pass auf dich auf!",
                    "casual": f"Bis dann, {name}!"
                },
                "welcome": {
                    "formal": f"Willkommen, {name}. Wir freuen uns, Sie hier zu haben.",
                    "friendly": f"Willkommen {name}! Schön, dich hier zu haben!",
                    "casual": f"Willkommen an Bord, {name}!"
                },
                "thanks": {
                    "formal": f"Danke, {name}. Ihr Beitrag wird geschätzt.",
                    "friendly": f"Danke {name}! Du bist toll!",
                    "casual": f"Danke {name}, du bist super!"
                }
            }
        }
        
        # Get the appropriate greeting
        try:
            greeting = greetings[language][greeting_type][style]
        except KeyError:
            # Fallback to English friendly if combination not found
            greeting = greetings["en"][greeting_type]["friendly"]
        
        # Add emoji if requested
        if include_emoji:
            emoji_map = {
                "hello": "👋",
                "goodbye": "👋",
                "welcome": "🎉",
                "thanks": "🙏"
            }
            greeting = f"{emoji_map.get(greeting_type, '😊')} {greeting}"
        
        return greeting


# Export the tool class for discovery
__all__ = ["SimpleGreetingTool"]