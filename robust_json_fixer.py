#!/usr/bin/env python3
"""
Robust JSON Fixer - Handles severely malformed JSON files
"""

import json
import re
import sys
import os
from typing import Optional, Dict, Any, List


class RobustJSONFixer:
    """Robust JSON fixer for severely malformed JSON files"""
    
    def __init__(self):
        self.fixes_applied = []
    
    def fix_severely_malformed_json(self, content: str) -> str:
        """Fix severely malformed JSON using multiple strategies"""
        original = content
        
        print("🔧 Applying robust fixes...")
        
        # Strategy 1: Fix the most common issues
        content = self._fix_common_issues(content)
        
        # Strategy 2: Use regex-based approach for nested quotes
        content = self._fix_nested_quotes_regex(content)
        
        # Strategy 3: Fix newlines in strings
        content = self._fix_newlines_robust(content)
        
        # Strategy 4: Final cleanup
        content = self._final_cleanup(content)
        
        if content != original:
            self.fixes_applied.append("Applied robust JSON fixes")
        
        return content
    
    def _fix_common_issues(self, content: str) -> str:
        """Fix common JSON issues"""
        # Fix trailing commas
        content = re.sub(r',(\s*[}\]])', r'\1', content)
        
        # Fix single quotes
        content = re.sub(r"'([^']*)':", r'"\1":', content)
        content = re.sub(r":\s*'([^']*)'", r': "\1"', content)
        
        # Fix booleans
        content = re.sub(r'\bTrue\b', 'true', content)
        content = re.sub(r'\bFalse\b', 'false', content)
        content = re.sub(r'\bNone\b', 'null', content)
        
        # Remove comments
        content = re.sub(r'//.*$', '', content, flags=re.MULTILINE)
        content = re.sub(r'/\*.*?\*/', '', content, flags=re.DOTALL)
        
        return content
    
    def _fix_nested_quotes_regex(self, content: str) -> str:
        """Fix nested quotes using aggressive regex approach"""
        print("  📝 Fixing nested quotes...")
        
        # This is a more aggressive approach that handles the specific pattern
        # we see in the odoo_1.json file
        
        # Pattern to find string values with nested quotes
        # Look for: "key": "value with "nested" quotes"
        def fix_quotes_in_value(match):
            key = match.group(1)
            value = match.group(2)
            
            # Escape all quotes in the value
            value = value.replace('"', '\\"')
            
            return f'"{key}": "{value}"'
        
        # Use a more comprehensive regex pattern
        # This pattern matches string values that contain quotes
        pattern = r'"([^"]+)":\s*"([^"]*(?:"[^"]*)*[^"]*)"'
        
        # Apply the fix multiple times to handle deeply nested cases
        for _ in range(3):  # Run multiple times to catch all cases
            content = re.sub(pattern, fix_quotes_in_value, content)
        
        return content
    
    def _fix_newlines_robust(self, content: str) -> str:
        """Robust fix for newlines in JSON strings"""
        print("  📝 Fixing newlines...")
        
        # Replace literal newlines with \n in string values
        lines = content.split('\n')
        fixed_lines = []
        
        in_string = False
        for line in lines:
            if not in_string:
                # Check if this line starts a string value
                if '": "' in line:
                    in_string = True
                    fixed_lines.append(line)
                else:
                    fixed_lines.append(line)
            else:
                # We're inside a string value
                if line.strip().endswith('",') or line.strip().endswith('"'):
                    # String ends on this line
                    in_string = False
                    fixed_lines.append(line)
                else:
                    # This is a continuation of the string
                    # Replace literal newline with \n
                    if line.strip():
                        fixed_lines.append(line)
                    else:
                        fixed_lines.append('\\n')
        
        return '\n'.join(fixed_lines)
    
    def _final_cleanup(self, content: str) -> str:
        """Final cleanup of the JSON"""
        print("  📝 Final cleanup...")
        
        # Remove any remaining problematic characters
        content = re.sub(r'\n(?=\s*[}\]])', '', content)  # Remove newlines before closing brackets
        
        # Ensure proper spacing
        content = re.sub(r'\s+', ' ', content)  # Normalize whitespace
        content = re.sub(r'\s*([{}[\]",:])\s*', r'\1', content)  # Remove spaces around delimiters
        content = re.sub(r'([{}[\]",:])\s*([{}[\]",:])', r'\1\2', content)  # Remove spaces between delimiters
        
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
            print("🔧 Severely malformed JSON detected, applying robust fixes...")
        
        # Apply robust fixes
        fixed_content = self.fix_severely_malformed_json(content)
        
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
            
            # Try one more approach - manual reconstruction
            print("\n🔄 Attempting manual reconstruction...")
            try:
                result = self._manual_reconstruction(fixed_content)
                if result:
                    print("✅ JSON successfully reconstructed!")
                    return result
            except Exception as recon_error:
                print(f"❌ Manual reconstruction failed: {recon_error}")
            
            return None
    
    def _manual_reconstruction(self, content: str) -> Optional[Dict[Any, Any]]:
        """Attempt to manually reconstruct the JSON"""
        try:
            # This is a last resort approach
            # Try to extract the data structure manually
            
            # Find all the instruction/input/output objects
            objects = []
            
            # Split by object boundaries
            parts = re.split(r'},\s*{', content)
            
            for part in parts:
                # Clean up the part
                part = part.strip()
                if part.startswith('{'):
                    part = part[1:]
                if part.endswith('}'):
                    part = part[:-1]
                
                # Try to extract the three fields
                instruction_match = re.search(r'"instruction":\s*"([^"]*(?:\\"[^"]*)*)"', part)
                input_match = re.search(r'"input":\s*"([^"]*(?:\\"[^"]*)*)"', part)
                output_match = re.search(r'"output":\s*"([^"]*(?:\\"[^"]*)*)"', part)
                
                if instruction_match and input_match and output_match:
                    obj = {
                        "instruction": instruction_match.group(1).replace('\\"', '"'),
                        "input": input_match.group(1).replace('\\"', '"'),
                        "output": output_match.group(1).replace('\\"', '"')
                    }
                    objects.append(obj)
            
            if objects:
                return objects
            
        except Exception as e:
            print(f"Manual reconstruction error: {e}")
        
        return None
    
    def _show_error_context(self, content: str, error: json.JSONDecodeError) -> None:
        """Show context around JSON parsing error"""
        try:
            error_pos = error.pos
            lines = content.split('\n')
            
            # Find which line contains the error
            current_pos = 0
            error_line = 0
            for i, line in enumerate(lines):
                if current_pos + len(line) + 1 > error_pos:
                    error_line = i
                    break
                current_pos += len(line) + 1
            
            print(f"\n📍 Error location: Line {error_line + 1}, Column {error_pos - current_pos + 1}")
            print("Context around error:")
            
            start_line = max(0, error_line - 2)
            end_line = min(len(lines), error_line + 3)
            
            for i in range(start_line, end_line):
                line_num = i + 1
                marker = ">>> " if i == error_line else "    "
                line_content = lines[i][:100] + "..." if len(lines[i]) > 100 else lines[i]
                print(f"{marker}{line_num:3d}: {line_content}")
                
                if i == error_line:
                    col_pos = error_pos - current_pos
                    pointer = " " * (col_pos + 8) + "^"
                    print(pointer)
        except:
            print("Could not determine error context")
    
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
    print("🔧 Robust JSON Fixer")
    print("=" * 30)
    
    # Get file path from user
    file_path = input("Enter JSON file path: ").strip()
    if not file_path:
        print("❌ No file path provided")
        return 1
    
    # Initialize fixer
    fixer = RobustJSONFixer()
    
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
