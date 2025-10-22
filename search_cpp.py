#!/usr/bin/env python3
"""
Comprehensive Code Search Script
Searches for multiple patterns across all files in a project
"""

import os
import sys
import re
from pathlib import Path
import fnmatch


def search_patterns_in_file(file_path, patterns, case_sensitive=False):
    """
    Search for multiple patterns in a file and return all matches.
    
    Args:
        file_path (str): Path to the file to search
        patterns (list): List of patterns to search for
        case_sensitive (bool): Whether to perform case-sensitive search
    
    Returns:
        dict: Dictionary with pattern as key and list of (line_number, line_content) as value
    """
    results = {}
    
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
            for line_num, line in enumerate(file, 1):
                line_content = line.rstrip('\n\r')
                
                for pattern in patterns:
                    if pattern not in results:
                        results[pattern] = []
                    
                    search_line = line_content if case_sensitive else line_content.lower()
                    search_term = pattern if case_sensitive else pattern.lower()
                    
                    if search_term in search_line:
                        results[pattern].append((line_num, line_content))
                        
    except (UnicodeDecodeError, PermissionError, FileNotFoundError) as e:
        print(f"Warning: Could not read file {file_path}: {e}")
    
    return results

def get_searchable_files(directory, include_extensions=None, exclude_dirs=None):
    """
    Get all searchable files from the directory recursively.
    
    Args:
        directory (str): Root directory to search
        include_extensions (set): Set of file extensions to include (e.g., {'.cpp', '.h'})
        exclude_dirs (set): Set of directory names to exclude
    
    Returns:
        list: List of file paths
    """
    if include_extensions is None:
        # Default to common source code extensions
        include_extensions = {
            '.cpp', '.cc', '.cxx', '.c++', '.c',     # C++ source
            '.h', '.hpp', '.hxx', '.h++', '.hh',     # C++ headers
            '.py',                                   # Python
            '.js', '.ts',                           # JavaScript/TypeScript
            '.java',                                # Java
            '.cs',                                  # C#
            '.go',                                  # Go
            '.rs',                                  # Rust
            '.php',                                 # PHP
            '.rb',                                  # Ruby
            '.swift',                               # Swift
            '.kt',                                  # Kotlin
            '.scala',                               # Scala
            '.m', '.mm',                            # Objective-C
            '.txt', '.md', '.rst',                  # Documentation
            '.yaml', '.yml', '.json', '.xml',       # Config files
            '.cmake', '.make', '.mk',               # Build files
            '.sh', '.bat', '.ps1',                  # Scripts
        }
    
    if exclude_dirs is None:
        exclude_dirs = {
            '.git', '.svn', '.hg',                  # Version control
            'build', 'cmake-build-debug', 'cmake-build-release',  # Build directories
            '.vscode', '.idea', '.vs',              # IDE directories
            'node_modules', '__pycache__', '.pytest_cache',  # Dependencies/cache
            'bin', 'obj', 'target', 'dist',         # Output directories
        }
    
    searchable_files = []
    
    for root, dirs, files in os.walk(directory):
        # Filter out excluded directories
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        
        for file in files:
            file_path = Path(root) / file
            if file_path.suffix.lower() in include_extensions:
                searchable_files.append(str(file_path))
    
    return sorted(searchable_files)

def search_project(directory, search_patterns, case_sensitive=False, show_context=True):
    """
    Search for multiple patterns across an entire project.
    
    Args:
        directory (str): Project directory to search
        search_patterns (list): List of patterns to search for
        case_sensitive (bool): Whether search should be case-sensitive
        show_context (bool): Whether to show context around matches
    """
    print(f"Searching in: {os.path.abspath(directory)}")
    print(f"Patterns: {search_patterns}")
    print(f"Case sensitive: {case_sensitive}")
    print("=" * 80)
    
    # Get all searchable files
    files = get_searchable_files(directory)
    print(f"Scanning {len(files)} files...\n")
    
    # Track overall statistics
    total_matches = 0
    files_with_matches = 0
    pattern_stats = {pattern: 0 for pattern in search_patterns}
    
    for file_path in files:
        file_results = search_patterns_in_file(file_path, search_patterns, case_sensitive)
        
        # Check if this file has any matches
        has_matches = any(matches for matches in file_results.values())
        
        if has_matches:
            files_with_matches += 1
            relative_path = os.path.relpath(file_path, directory)
            print(f"📁 {relative_path}")
            
            for pattern, matches in file_results.items():
                if matches:
                    pattern_stats[pattern] += len(matches)
                    total_matches += len(matches)
                    print(f"   🔍 Pattern '{pattern}' - {len(matches)} match(es):")
                    
                    for line_num, line_content in matches:
                        print(f"      Line {line_num:4d}: {line_content.strip()}")
                        
                        # Show context if requested and not too many matches
                        if show_context and len(matches) <= 3:
                            try:
                                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                                    lines = f.readlines()
                                
                                # Show 1 line before and after
                                start_line = max(0, line_num - 2)
                                end_line = min(len(lines), line_num + 1)
                                
                                for i in range(start_line, end_line):
                                    if i + 1 != line_num:  # Don't repeat the match line
                                        print(f"           {i + 1:4d}: {lines[i].rstrip()}")
                            except:
                                pass
                    print()
            print()
    
    # Print summary
    print("=" * 80)
    print("SEARCH SUMMARY:")
    print(f"Files scanned: {len(files)}")
    print(f"Files with matches: {files_with_matches}")
    print(f"Total matches: {total_matches}")
    print("\nMatches per pattern:")
    for pattern, count in pattern_stats.items():
        print(f"  '{pattern}': {count} matches")

def main():
    """Main function to run the comprehensive search."""
    
    # Polygon processing related patterns we need to find
    default_patterns = [
        # Config and epsilon
        "epsilon",
        "config.epsilon",
        "epsilon_",
        
        # OpenCV contour functions
        "findContours",
        "cv::findContours",
        "cv2.findContours",
        "approxPolyDP",
        "cv::approxPolyDP", 
        "cv2.approxPolyDP",
        
        # Shape utility functions
        "contours2Shapes",
        "contour2QPoints",
        "PolygonShape",
        "shape_utility",
        
        # General contour/polygon terms
        "contour",
        "polygon",
        "binary_mask",
        "mask",
        
        # Config file inclusion
        "Config",
        "#include \"config",
        "#include \"Config",
    ]
    
    if len(sys.argv) < 2:
        print("Comprehensive Project Search Tool")
        print("=" * 50)
        
        # Get project directory
        project_dir = input("Enter project directory path: ").strip()
        if not project_dir:
            project_dir = "."
        
        # Ask if user wants custom patterns
        use_default = input("Use default polygon/epsilon search patterns? (Y/n): ").strip().lower()
        
        if use_default != 'n':
            patterns = default_patterns
        else:
            patterns_input = input("Enter search patterns (comma-separated): ").strip()
            patterns = [p.strip() for p in patterns_input.split(',') if p.strip()]
        
        case_sensitive = input("Case sensitive search? (y/N): ").strip().lower() == 'y'
        show_context = input("Show context around matches? (Y/n): ").strip().lower() != 'n'
        
    else:
        # Command line usage
        project_dir = sys.argv[1]
        if len(sys.argv) > 2:
            patterns = [p.strip() for p in ' '.join(sys.argv[2:]).split(',')]
        else:
            patterns = default_patterns
        
        case_sensitive = '--case-sensitive' in sys.argv
        show_context = '--no-context' not in sys.argv
    
    # Validate directory
    if not os.path.isdir(project_dir):
        print(f"Error: Directory '{project_dir}' does not exist!")
        return
    
    # Run the search
    search_project(project_dir, patterns, case_sensitive, show_context)

if __name__ == "__main__":
    main()