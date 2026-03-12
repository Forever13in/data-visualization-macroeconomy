#!/usr/bin/env python3
"""Run all tests for the economic data visualization project.

This script provides a simple interface to run all tests in the project.
It supports various reporting formats and can generate coverage reports.
"""
import argparse
import subprocess
import sys
import os


def run_tests(coverage: bool = False, report: bool = False):
    """
    Run all tests for the project.
    
    Args:
        coverage: Whether to generate coverage report
        report: Whether to generate HTML coverage report
    """
    project_dir = os.path.dirname(os.path.abspath(__file__))
    tests_dir = os.path.join(project_dir, 'tests')
    
    if not os.path.exists(tests_dir):
        print("Error: Tests directory not found")
        sys.exit(1)
        
    # Run tests
    if coverage:
        print("Running tests with coverage...")
        cmd = [
            sys.executable, '-m', 'coverage', 'run',
            '-m', 'unittest', 'discover', tests_dir
        ]
    else:
        print("Running tests...")
        cmd = [
            sys.executable, '-m', 'unittest', 'discover', tests_dir
        ]
        
    try:
        subprocess.run(cmd, check=True)
        print("\n✅ All tests passed!")
        
        if coverage:
            if report:
                print("\nGenerating HTML coverage report...")
                coverage_cmd = [sys.executable, '-m', 'coverage', 'html']
                subprocess.run(coverage_cmd, check=True)
                report_path = os.path.join(project_dir, 'htmlcov', 'index.html')
                print(f"HTML report generated at: file://{report_path}")
            else:
                print("\nGenerating coverage report...")
                coverage_cmd = [sys.executable, '-m', 'coverage', 'report']
                subprocess.run(coverage_cmd, check=True)
                
    except subprocess.CalledProcessError:
        print("\n❌ Some tests failed!")
        sys.exit(1)
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)


def run_pytest(coverage: bool = False, report: bool = False, verbose: bool = False):
    """
    Run tests using pytest with optional coverage.
    
    Args:
        coverage: Whether to generate coverage report
        report: Whether to generate HTML coverage report
        verbose: Whether to run in verbose mode
    """
    project_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Run tests with pytest
    cmd = [sys.executable, '-m', 'pytest']
    
    if verbose:
        cmd.append('-v')
        
    if coverage:
        cmd.extend(['--cov', 'src', '--cov-report', 'term'])
        
    if report:
        cmd.extend(['--cov-report', 'html'])
        
    cmd.append('tests/')
        
    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError:
        print("\n❌ Some tests failed!")
        sys.exit(1)
    except FileNotFoundError as e:
        print(f"Error: {e}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Run tests for economic data visualization project"
    )
    
    parser.add_argument(
        '-c', '--coverage',
        action='store_true',
        help="Generate coverage report"
    )
    
    parser.add_argument(
        '-r', '--report',
        action='store_true',
        help="Generate HTML coverage report"
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help="Run in verbose mode"
    )
    
    parser.add_argument(
        '--pytest',
        action='store_true',
        help="Use pytest instead of unittest"
    )
    
    parser.add_argument(
        '--test',
        help="Run specific test module"
    )
    
    args = parser.parse_args()
    
    if args.test:
        # Run specific test module
        if args.pytest:
            cmd = [sys.executable, '-m', 'pytest', args.test]
            if args.verbose:
                cmd.append('-v')
            try:
                subprocess.run(cmd, check=True)
            except subprocess.CalledProcessError:
                sys.exit(1)
        else:
            cmd = [sys.executable, '-m', 'unittest', args.test]
            try:
                subprocess.run(cmd, check=True)
            except subprocess.CalledProcessError:
                sys.exit(1)
                
    elif args.pytest:
        run_pytest(args.coverage, args.report, args.verbose)
    else:
        run_tests(args.coverage, args.report)


if __name__ == '__main__':
    main()
