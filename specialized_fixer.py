#!/usr/bin/env python3
"""
Specialized JSON Fixer - Designed specifically for odoo_1.json type files
"""

import json
import re
import sys
import os
from typing import Optional, Dict, Any, List


class SpecializedJSONFixer:
    """Specialized fixer for odoo_1.json type files"""
    
    def __init__(self):
        self.fixes_applied = []
    
    def fix_odoo_json(self, content: str) -> List[Dict[str, str]]:
        """Fix odoo_1.json specifically by extracting the data structure"""
        print("🔧 Applying specialized fixes for Odoo JSON...")
        
        # This approach extracts the data by parsing the structure manually
        # rather than trying to fix the JSON syntax
        
        objects = []
        
        # Split the content into individual objects
        # Look for the pattern: { "instruction": ..., "input": ..., "output": ... }
        
        # First, let's clean up the content
        content = self._clean_content(content)
        
        # Extract objects using regex
        objects = self._extract_objects(content)
        
        if objects:
            self.fixes_applied.append("Extracted data from malformed JSON")
            print(f"✅ Successfully extracted {len(objects)} objects")
        
        return objects
    
    def _clean_content(self, content: str) -> str:
        """Clean the content for better parsing"""
        # Remove comments
        content = re.sub(r'//.*$', '', content, flags=re.MULTILINE)
        content = re.sub(r'/\*.*?\*/', '', content, flags=re.DOTALL)
        
        # Fix obvious issues
        content = re.sub(r',(\s*[}\]])', r'\1', content)  # Remove trailing commas
        content = re.sub(r'\bTrue\b', 'true', content)
        content = re.sub(r'\bFalse\b', 'false', content)
        content = re.sub(r'\bNone\b', 'null', content)
        
        return content
    
    def _extract_objects(self, content: str) -> List[Dict[str, str]]:
        """Extract objects from the content using regex patterns"""
        objects = []
        
        # Pattern to match the structure: { "instruction": "...", "input": "...", "output": "..." }
        # This is a more flexible approach that handles the malformed structure
        
        # Split by object boundaries more intelligently
        # Look for patterns that indicate object boundaries
        object_patterns = re.findall(
            r'\{\s*"instruction":\s*"([^"]*(?:\\"[^"]*)*)"[^}]*"input":\s*"([^"]*(?:\\"[^"]*)*)"[^}]*"output":\s*"([^"]*(?:\\"[^"]*)*)"[^}]*\}',
            content,
            re.DOTALL
        )
        
        for match in object_patterns:
            instruction, input_val, output = match
            
            # Clean up the extracted values
            instruction = self._clean_string_value(instruction)
            input_val = self._clean_string_value(input_val)
            output = self._clean_string_value(output)
            
            obj = {
                "instruction": instruction,
                "input": input_val,
                "output": output
            }
            objects.append(obj)
        
        # If the above didn't work, try a different approach
        if not objects:
            objects = self._extract_objects_alternative(content)
        
        return objects
    
    def _extract_objects_alternative(self, content: str) -> List[Dict[str, str]]:
        """Alternative method to extract objects"""
        objects = []
        
        # Split by lines and look for the pattern
        lines = content.split('\n')
        current_obj = {}
        current_field = None
        current_value = ""
        in_string = False
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Look for field definitions
            if '"instruction":' in line:
                if current_obj:
                    objects.append(current_obj)
                current_obj = {"instruction": "", "input": "", "output": ""}
                current_field = "instruction"
                # Extract the value
                match = re.search(r'"instruction":\s*"([^"]*(?:\\"[^"]*)*)"', line)
                if match:
                    current_obj["instruction"] = self._clean_string_value(match.group(1))
                else:
                    # Multi-line value
                    in_string = True
                    current_value = ""
            elif '"input":' in line:
                current_field = "input"
                match = re.search(r'"input":\s*"([^"]*(?:\\"[^"]*)*)"', line)
                if match:
                    current_obj["input"] = self._clean_string_value(match.group(1))
                else:
                    in_string = True
                    current_value = ""
            elif '"output":' in line:
                current_field = "output"
                match = re.search(r'"output":\s*"([^"]*(?:\\"[^"]*)*)"', line)
                if match:
                    current_obj["output"] = self._clean_string_value(match.group(1))
                else:
                    in_string = True
                    current_value = ""
            elif in_string and current_field:
                # Continue reading the string value
                if line.endswith('",') or line.endswith('"'):
                    # End of string
                    current_value += line.rstrip('",')
                    current_obj[current_field] = self._clean_string_value(current_value)
                    in_string = False
                    current_value = ""
                else:
                    current_value += line + " "
        
        # Add the last object if it exists
        if current_obj and current_obj.get("instruction"):
            objects.append(current_obj)
        
        return objects
    
    def _clean_string_value(self, value: str) -> str:
        """Clean a string value"""
        if not value:
            return ""
        
        # Remove escaped quotes
        value = value.replace('\\"', '"')
        
        # Replace literal newlines with actual newlines
        value = value.replace('\\n', '\n')
        
        # Clean up any remaining escape sequences
        value = value.replace('\\\\', '\\')
        
        return value.strip()
    
    def validate_and_fix(self, file_path: str) -> Optional[List[Dict[str, str]]]:
        """Validate JSON and attempt to fix errors"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
        except FileNotFoundError:
            print(f"❌ Error: File '{file_path}' not found")
            return None
        except Exception as e:
            print(f"❌ Error reading file: {e}")
            return None
        
        # Try parsing original content first
        try:
            result = json.loads(content)
            print("✅ JSON is already valid!")
            return result
        except json.JSONDecodeError:
            print("🔧 Malformed JSON detected, applying specialized fixes...")
        
        # Apply specialized fixes
        fixed_data = self.fix_odoo_json(content)
        
        if fixed_data:
            print("✅ JSON successfully fixed and parsed!")
            if self.fixes_applied:
                print(f"Applied fixes: {', '.join(self.fixes_applied)}")
            return fixed_data
        else:
            print("❌ Could not extract data from malformed JSON")
            return None
    
    def save_fixed_json(self, data: List[Dict[str, str]], output_path: str) -> bool:
        """Save fixed JSON to file"""
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print(f"💾 Fixed JSON saved to: {output_path}")
            return True
        except Exception as e:
            print(f"❌ Error saving file: {e}")
            return False


def main():
    """Main application entry point"""
    print("🔧 Specialized JSON Fixer for Odoo Files")
    print("=" * 40)
    
    # Get file path from user
    file_path = input("Enter JSON file path: ").strip()
    if not file_path:
        print("❌ No file path provided")
        return 1
    
    # Initialize fixer
    fixer = SpecializedJSONFixer()
    
    # Validate and fix JSON
    fixed_data = fixer.validate_and_fix(file_path)
    if fixed_data is None:
        return 1
    
    # Ask if user wants to save fixed version
    save_choice = input("\nSave fixed JSON? (y/n): ").strip().lower()
    if save_choice in ['y', 'yes']:
        output_path = input("Enter output file path (or press Enter for 'fixed_' prefix): ").strip()
        if not output_path:
            base_name = os.path.splitext(file_path)[0]
            ext = os.path.splitext(file_path)[1]
            output_path = f"{base_name}_fixed{ext}"
        
        fixer.save_fixed_json(fixed_data, output_path)
    
    print("\n✅ Process completed!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
