#!/usr/bin/env python3
"""
Verification script to check for hardcoded secrets before making repository public.
Run this script to ensure no credentials are accidentally committed.
"""

import os
import re
import sys
from pathlib import Path

# Patterns to search for (potential secrets)
PATTERNS = {
    'password': r'password\s*=\s*["\'](?!.*\$\{)(?!.*getenv)([^"\']{3,})["\']',
    'api_key': r'api[_-]?key\s*=\s*["\'](?!.*\$\{)(?!.*getenv)([^"\']{10,})["\']',
    'api_secret': r'api[_-]?secret\s*=\s*["\'](?!.*\$\{)(?!.*getenv)([^"\']{10,})["\']',
    'hardcoded_pass': r':\s*["\']?admin123["\']?',
    'connection_string': r'postgresql://[^:]+:[^@]+@',
}

# Files/directories to exclude
EXCLUDE_PATTERNS = [
    '.git',
    '__pycache__',
    'agent-env',
    'venv',
    '.venv',
    'node_modules',
    '.env',
    '.env.example',
    'env.example',
    'SECURITY_CHECKLIST.md',
    'CHANGES_SUMMARY.md',
    'PROJECT_AUDIT.md',
    'verify_no_secrets.py',
    '.pyc',
    '.log',
]

# File extensions to check
CHECK_EXTENSIONS = ['.py', '.yml', '.yaml', '.ini', '.conf', '.cfg', '.json', '.env.example']

def should_check_file(file_path):
    """Determine if a file should be checked for secrets."""
    file_str = str(file_path)
    
    # Check if file matches exclude patterns
    for pattern in EXCLUDE_PATTERNS:
        if pattern in file_str:
            return False
    
    # Check if file has a checkable extension
    return any(file_str.endswith(ext) for ext in CHECK_EXTENSIONS)

def check_file(file_path):
    """Check a single file for potential secrets."""
    issues = []
    
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            
        for pattern_name, pattern in PATTERNS.items():
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                # Get line number
                line_num = content[:match.start()].count('\n') + 1
                
                # Get the matched text (truncate if too long)
                matched_text = match.group(0)
                if len(matched_text) > 50:
                    matched_text = matched_text[:47] + '...'
                
                issues.append({
                    'file': str(file_path),
                    'line': line_num,
                    'type': pattern_name,
                    'match': matched_text
                })
    
    except Exception as e:
        print(f"Warning: Could not read {file_path}: {e}")
    
    return issues

def main():
    """Main verification function."""
    print("=" * 70)
    print("Scanning for hardcoded secrets...")
    print("=" * 70)
    
    project_root = Path(__file__).parent
    all_issues = []
    files_checked = 0
    
    # Walk through all files
    for root, dirs, files in os.walk(project_root):
        # Remove excluded directories from search
        dirs[:] = [d for d in dirs if d not in EXCLUDE_PATTERNS]
        
        for file in files:
            file_path = Path(root) / file
            
            if should_check_file(file_path):
                files_checked += 1
                issues = check_file(file_path)
                all_issues.extend(issues)
    
    print(f"\nChecked {files_checked} files\n")
    
    if all_issues:
        print("[FAIL] FOUND POTENTIAL SECRETS:\n")
        print("-" * 70)
        
        for issue in all_issues:
            print(f"File: {issue['file']}")
            print(f"Line: {issue['line']}")
            print(f"Type: {issue['type']}")
            print(f"Match: {issue['match']}")
            print("-" * 70)
        
        print(f"\n[FAIL] Found {len(all_issues)} potential secret(s)")
        print("\n[WARNING] DO NOT make this repository public until these are fixed!")
        return 1
    else:
        print("[SUCCESS] No hardcoded secrets found!")
        print("\n[OK] Repository appears safe for public release")
        print("\nReminder: Before pushing to public repository:")
        print("  1. Revoke any previously exposed API keys")
        print("  2. Create your local .env file (cp env.example .env)")
        print("  3. Clean Git history if it contains old secrets")
        print("  4. Review SECURITY_CHECKLIST.md for complete steps")
        return 0

if __name__ == "__main__":
    sys.exit(main())

