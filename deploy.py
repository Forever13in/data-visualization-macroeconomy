#!/usr/bin/env python3
"""
Automation script for deploying and testing the economic data visualization project.

This script provides functionality to:
1. Create and manage virtual environments
2. Install project dependencies
3. Run the Streamlit application
4. Run automated tests
5. Generate coverage reports
6. Perform health checks

Usage:
    python deploy.py [options]

Options:
    --install            Install dependencies and create virtual environment
    --run                Run the Streamlit application
    --test               Run all tests
    --coverage           Run tests and generate coverage report
    --health-check       Perform health check on running application
    --port PORT          Port number to use (default: 8501)
    --debug              Enable debug mode
"""
import argparse
import os
import subprocess
import sys
import time
import requests
from pathlib import Path


def get_project_root() -> Path:
    """Get the project root directory."""
    return Path(__file__).parent


def create_virtual_env(project_root: Path) -> None:
    """Create a virtual environment."""
    venv_path = project_root / "venv"
    
    if not venv_path.exists():
        print("Creating virtual environment...")
        subprocess.run([
            sys.executable, "-m", "venv", str(venv_path)
        ], check=True)
    else:
        print("Virtual environment already exists")


def install_dependencies(project_root: Path) -> None:
    """Install project dependencies."""
    venv_path = project_root / "venv"
    
    # Determine pip executable path
    if os.name == "nt":
        pip_executable = venv_path / "Scripts" / "pip.exe"
    else:
        pip_executable = venv_path / "bin" / "pip"
        
    requirements_file = project_root / "requirements.txt"
    
    print("Installing dependencies...")
    subprocess.run([
        str(pip_executable), "install", "-r", str(requirements_file)
    ], check=True)


def run_application(project_root: Path, port: int = 8501) -> subprocess.Popen:
    """Run the Streamlit application."""
    venv_path = project_root / "venv"
    
    # Determine streamlit executable path
    if os.name == "nt":
        streamlit_executable = venv_path / "Scripts" / "streamlit.exe"
    else:
        streamlit_executable = venv_path / "bin" / "streamlit"
        
    app_file = project_root / "app.py"
    
    print(f"Running Streamlit application on port {port}...")
    process = subprocess.Popen([
        str(streamlit_executable), "run", str(app_file), "--server.port", str(port)
    ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    return process


def run_tests(project_root: Path, coverage: bool = False) -> None:
    """Run the test suite."""
    venv_path = project_root / "venv"
    
    # Determine python executable path
    if os.name == "nt":
        python_executable = venv_path / "Scripts" / "python.exe"
    else:
        python_executable = venv_path / "bin" / "python"
        
    run_tests_script = project_root / "run_tests.py"
    
    print("Running tests...")
    cmd = [str(python_executable), str(run_tests_script)]
    
    if coverage:
        cmd.extend(["-c", "-r"])
        
    subprocess.run(cmd, check=True)


def perform_health_check(url: str = "http://localhost:8501", timeout: int = 5) -> bool:
    """Perform health check on the application."""
    try:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        
        print(f"Health check passed (HTTP {response.status_code})")
        print(f"Page title: {response.text.split('<title>')[1].split('</title>')[0]}")
        
        return True
    except Exception as e:
        print(f"Health check failed: {e}")
        return False


def main() -> None:
    """Main function to handle arguments and execute commands."""
    parser = argparse.ArgumentParser(
        description="Deploy and test the economic data visualization project"
    )
    
    parser.add_argument(
        "--install",
        action="store_true",
        help="Install dependencies and create virtual environment"
    )
    
    parser.add_argument(
        "--run",
        action="store_true",
        help="Run the Streamlit application"
    )
    
    parser.add_argument(
        "--test",
        action="store_true",
        help="Run all tests"
    )
    
    parser.add_argument(
        "--coverage",
        action="store_true",
        help="Run tests and generate coverage report"
    )
    
    parser.add_argument(
        "--health-check",
        action="store_true",
        help="Perform health check on running application"
    )
    
    parser.add_argument(
        "--port",
        type=int,
        default=8501,
        help="Port number to use (default: 8501)"
    )
    
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug mode"
    )
    
    args = parser.parse_args()
    project_root = get_project_root()
    
    # Debug mode
    if args.debug:
        print(f"Project root: {project_root}")
        print(f"Current working directory: {os.getcwd()}")
        
    # Install dependencies
    if args.install:
        create_virtual_env(project_root)
        install_dependencies(project_root)
        print("Installation completed successfully")
        
    # Run tests
    if args.test or args.coverage:
        create_virtual_env(project_root)  # Ensure venv exists
        install_dependencies(project_root)
        run_tests(project_root, args.coverage)
        
    # Run application
    if args.run:
        create_virtual_env(project_root)
        install_dependencies(project_root)
        process = run_application(project_root, args.port)
        
        try:
            # Wait for application to start
            print("Waiting for application to start...")
            time.sleep(5)
            
            # Perform health check
            if perform_health_check(f"http://localhost:{args.port}"):
                print(f"Application running on http://localhost:{args.port}")
                input("Press Enter to stop the application...")
        except KeyboardInterrupt:
            print("\nStopping application...")
        finally:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                
    # Health check only
    if args.health_check:
        perform_health_check(f"http://localhost:{args.port}")
        
    # If no arguments provided, show help
    if not any([args.install, args.run, args.test, args.coverage, args.health_check]):
        parser.print_help()


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as e:
        print(f"Error: {e}")
        sys.exit(e.returncode)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
