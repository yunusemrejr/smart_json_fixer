#!/usr/bin/env python3
"""
Advanced JSON Fixer - Specialized for complex JSON with nested quotes and newlines
"""

import json
import re
import sys
import os
from typing import Optional, Dict, Any


class AdvancedJSONFixer:
    """Advanced JSON error fixer for complex cases like odoo_1.json"""
    
    def __init__(self):
        self.fixes_applied = []
    
    def fix_complex_json(self, content: str) -> str:
        """Fix complex JSON with nested quotes and newlines"""
        original = content
        
        # Step 1: Fix the most obvious issues first
        content = self._fix_obvious_issues(content)
        
        # Step 2: Use a more sophisticated approach for nested quotes
        content = self._fix_nested_quotes_advanced(content)
        
        # Step 3: Fix any remaining newline issues
        content = self._fix_newlines_advanced(content)
        
        if content != original:
            self.fixes_applied.append("Applied advanced JSON fixes")
        
        return content
    
    def _fix_obvious_issues(self, content: str) -> str:
        """Fix obvious JSON issues"""
        # Fix trailing commas
        content = re.sub(r',(\s*[}\]])', r'\1', content)
        
        # Fix single quotes to double quotes
        content = re.sub(r"'([^']*)':", r'"\1":', content)
        content = re.sub(r":\s*'([^']*)'", r': "\1"', content)
        
        # Fix boolean values
        content = re.sub(r'\bTrue\b', 'true', content)
        content = re.sub(r'\bFalse\b', 'false', content)
        content = re.sub(r'\bNone\b', 'null', content)
        
        # Remove comments
        content = re.sub(r'//.*$', '', content, flags=re.MULTILINE)
        content = re.sub(r'/\*.*?\*/', '', content, flags=re.DOTALL)
        
        return content
    
    def _fix_nested_quotes_advanced(self, content: str) -> str:
        """Advanced fix for nested quotes using a state machine approach"""
        lines = content.split('\n')
        fixed_lines = []
        
        for line in lines:
            if not line.strip():
                fixed_lines.append(line)
                continue
                
            # Use a more sophisticated approach to fix quotes
            fixed_line = self._fix_line_quotes(line)
            fixed_lines.append(fixed_line)
        
        return '\n'.join(fixed_lines)
    
    def _fix_line_quotes(self, line: str) -> str:
        """Fix quotes in a single line using state machine"""
        if '": "' not in line:
            return line
        
        # Split the line into parts
        parts = line.split('": "', 1)
        if len(parts) != 2:
            return line
        
        key_part = parts[0]
        value_part = parts[1]
        
        # Find the end of the value (look for closing quote followed by comma or bracket)
        end_pattern = r'"(?:\s*[,}\]])'
        end_match = re.search(end_pattern, value_part)
        
        if not end_match:
            return line
        
        # Extract the value content
        value_content = value_part[:end_match.start()]
        rest = value_part[end_match.start():]
        
        # Fix quotes in the value content
        # Replace unescaped quotes with escaped quotes
        value_content = value_content.replace('\\"', 'TEMP_ESCAPED')
        value_content = value_content.replace('"', '\\"')
        value_content = value_content.replace('TEMP_ESCAPED', '\\"')
        
        # Reconstruct the line
        return f'{key_part}": "{value_content}{rest}'
    
    def _fix_newlines_advanced(self, content: str) -> str:
        """Advanced fix for newlines in JSON strings"""
        # This is a more sophisticated approach that handles the specific case
        # where newlines appear within string values
        
        # Find all string values and fix newlines within them
        def fix_newlines_in_string(match):
            key = match.group(1)
            value = match.group(2)
            
            # Replace literal newlines with \n
            value = value.replace('\n', '\\n')
            
            return f'"{key}": "{value}"'
        
        # Pattern to match string values that might contain newlines
        pattern = r'"([^"]+)":\s*"([^"]*(?:\\n[^"]*)*[^"]*)"'
        content = re.sub(pattern, fix_newlines_in_string, content)
        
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
            print("🔧 Complex JSON errors detected, applying advanced fixes...")
        
        # Apply advanced fixes
        fixed_content = self.fix_complex_json(content)
        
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
            print("💡 This JSON file may require manual intervention")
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
                print(f"{marker}{line_num:3d}: {lines[i][:100]}...")  # Truncate long lines
                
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
    print("🔧 Advanced JSON Fixer")
    print("=" * 30)
    
    # Get file path from user
    file_path = input("Enter JSON file path: ").strip()
    if not file_path:
        print("❌ No file path provided")
        return 1
    
    # Initialize fixer
    fixer = AdvancedJSONFixer()
    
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
