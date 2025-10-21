#!/usr/bin/env python3
"""
Smart JSON Fixer - A minimal tool to fix common JSON errors
"""

import json
import re
import sys
import os
from typing import Optional, Dict, Any


class JSONFixer:
    """Minimal JSON error fixer with smart error detection and correction"""
    
    def __init__(self):
        self.fixes_applied = []
    
    def fix_common_errors(self, content: str) -> str:
        """Apply common JSON fixes to content"""
        original = content
        
        # Fix unescaped quotes in strings (most critical for this file)
        content = self._fix_unescaped_quotes(content)
        
        # Fix literal newlines in strings
        content = self._fix_literal_newlines(content)
        
        # Fix trailing commas
        content = re.sub(r',(\s*[}\]])', r'\1', content)
        
        # Fix single quotes to double quotes
        content = re.sub(r"'([^']*)':", r'"\1":', content)  # Keys
        content = re.sub(r":\s*'([^']*)'", r': "\1"', content)  # Values
        
        # Fix missing quotes around keys (but not if already quoted)
        content = re.sub(r'(?<!")(\w+)(?=\s*:)', r'"\1"', content)
        
        # Fix boolean values
        content = re.sub(r'\bTrue\b', 'true', content)
        content = re.sub(r'\bFalse\b', 'false', content)
        content = re.sub(r'\bNone\b', 'null', content)
        
        # Fix comments (remove them)
        content = re.sub(r'//.*$', '', content, flags=re.MULTILINE)
        content = re.sub(r'/\*.*?\*/', '', content, flags=re.DOTALL)
        
        if content != original:
            self.fixes_applied.append("Applied common JSON fixes")
        
        return content
    
    def _fix_literal_newlines(self, content: str) -> str:
        """Fix literal newlines in JSON strings by converting them to \\n"""
        # Simple approach: replace literal newlines within string values with \n
        
        # First, handle the specific case where we have literal newlines in string values
        # Pattern: "value with \n literal newlines"
        def fix_newlines_in_string(match):
            value = match.group(1)
            # Replace literal newlines with \n
            value = value.replace('\n', '\\n')
            return f'"{value}"'
        
        # Apply the fix to string values that contain literal newlines
        content = re.sub(r'"([^"]*\n[^"]*)"', fix_newlines_in_string, content)
        
        return content
    
    def _show_error_context(self, content: str, error: json.JSONDecodeError) -> None:
        """Show context around JSON parsing error"""
        try:
            error_pos = error.pos
            lines = content.split('\n')
            
            # Find which line contains the error
            current_pos = 0
            error_line = 0
            for i, line in enumerate(lines):
                if current_pos + len(line) + 1 > error_pos:  # +1 for newline
                    error_line = i
                    break
                current_pos += len(line) + 1
            
            # Show context around the error
            print(f"\n📍 Error location: Line {error_line + 1}, Column {error_pos - current_pos + 1}")
            print("Context around error:")
            
            start_line = max(0, error_line - 2)
            end_line = min(len(lines), error_line + 3)
            
            for i in range(start_line, end_line):
                line_num = i + 1
                marker = ">>> " if i == error_line else "    "
                print(f"{marker}{line_num:3d}: {lines[i]}")
                
                if i == error_line:
                    # Show pointer to exact error position
                    col_pos = error_pos - current_pos
                    pointer = " " * (col_pos + 8) + "^"
                    print(pointer)
        except:
            print("Could not determine error context")
    
    def _fix_unescaped_quotes(self, content: str) -> str:
        """Fix unescaped quotes within string values"""
        # Simple but effective approach: use regex to find and fix unescaped quotes in string values
        import re
        
        # This regex finds string values that contain unescaped quotes
        # Pattern: "key": "value with "quotes" inside"
        def fix_quotes_in_string(match):
            key = match.group(1)
            value = match.group(2)
            
            # Escape any unescaped quotes within the value
            # Replace " with \" but avoid double-escaping
            value = value.replace('\\"', 'TEMP_ESCAPED_QUOTE')  # Temporarily replace already escaped quotes
            value = value.replace('"', '\\"')  # Escape unescaped quotes
            value = value.replace('TEMP_ESCAPED_QUOTE', '\\"')  # Restore already escaped quotes
            
            return f'"{key}": "{value}"'
        
        # Apply the fix using a more comprehensive regex
        # This pattern matches: "key": "value" where value may contain quotes
        pattern = r'"([^"]+)":\s*"([^"]*(?:"[^"]*)*[^"]*)"'
        content = re.sub(pattern, fix_quotes_in_string, content)
        
        return content
    
    def validate_and_fix(self, file_path: str) -> Optional[Dict[Any, Any]]:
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
            return json.loads(content)
        except json.JSONDecodeError:
            print("🔧 JSON errors detected, attempting to fix...")
        
        # Apply fixes
        fixed_content = self.fix_common_errors(content)
        
        # Try parsing fixed content
        try:
            result = json.loads(fixed_content)
            print("✅ JSON successfully fixed and parsed!")
            if self.fixes_applied:
                print(f"Applied fixes: {', '.join(self.fixes_applied)}")
            return result
        except json.JSONDecodeError as e:
            print(f"❌ Could not fix JSON: {e}")
            self._show_error_context(fixed_content, e)
            print("💡 Try manually fixing the remaining errors")
            
            # Try specialized approach for complex files
            print("\n🔄 Attempting specialized extraction...")
            try:
                from specialized_fixer import SpecializedJSONFixer
                specialized_fixer = SpecializedJSONFixer()
                result = specialized_fixer.validate_and_fix(file_path)
                if result:
                    print("✅ Successfully extracted data using specialized approach!")
                    return result
            except ImportError:
                print("Specialized fixer not available")
            except Exception as spec_error:
                print(f"Specialized approach failed: {spec_error}")
            
            return None
    
    def save_fixed_json(self, data: Dict[Any, Any], output_path: str) -> bool:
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
    print("🔧 Smart JSON Fixer")
    print("=" * 30)
    
    # Get file path from user
    file_path = input("Enter JSON file path: ").strip()
    if not file_path:
        print("❌ No file path provided")
        return 1
    
    # Initialize fixer
    fixer = JSONFixer()
    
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
