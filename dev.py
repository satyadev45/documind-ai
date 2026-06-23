#!/usr/bin/env python3
"""
Quick dev setup and run script.
"""

import os
import sys
import subprocess
import argparse

def setup_development():
    """Initialize everything for development."""
    print("Setting up dev environment...\n")
    
    # Backend venv
    print("Setting up backend...")
    backend_venv = os.path.join("backend", "venv")
    if not os.path.exists(backend_venv):
        print("  Creating virtual environment...")
        subprocess.run([sys.executable, "-m", "venv", backend_venv], check=True)
    
    # Install deps
    pip_path = os.path.join(backend_venv, "Scripts", "pip") if os.name == "nt" else os.path.join(backend_venv, "bin", "pip")
    print("  Installing Python packages...")
    subprocess.run([pip_path, "install", "-r", "backend/requirements.txt"], check=True)
    
    # Setup .env if missing
    if not os.path.exists("backend/.env"):
        subprocess.run(["cp", "backend/.env.example", "backend/.env"], check=True)
        print("  Created backend/.env - add your OpenAI API key!")
    
    # Frontend
    print("\nSetting up frontend...")
    if not os.path.exists(os.path.join("frontend", "node_modules")):
        print("  Installing npm packages...")
        os.chdir("frontend")
        subprocess.run(["npm", "install"], check=True)
        os.chdir("..")
    
    if not os.path.exists("frontend/.env"):
        subprocess.run(["cp", "frontend/.env.example", "frontend/.env"], check=True)
    
    print("\nDone! Run: python dev.py start")

def start_development():
    """Start both servers locally."""
    print("Starting dev servers...\n")
    
    print("Backend on http://localhost:8000")
    backend_venv = os.path.join("backend", "venv", "Scripts", "python") if os.name == "nt" else os.path.join("backend", "venv", "bin", "python")
    backend_process = subprocess.Popen([backend_venv, "backend/main.py"])
    
    # Start frontend
    print("Starting frontend on port 3000...")
    frontend_process = subprocess.Popen(["npm", "start"], cwd="frontend")
    
    print("\n✅ Servers started!")
    print("Frontend: http://localhost:3000")
    print("Backend: http://localhost:8000")
    print("API Docs: http://localhost:8000/docs")
    print("\nPress Ctrl+C to stop servers")
    
    try:
        backend_process.wait()
        frontend_process.wait()
    except KeyboardInterrupt:
        print("\n\nShutting down...")
        backend_process.terminate()
        frontend_process.terminate()
        backend_process.wait()
        frontend_process.wait()
        print("✅ Servers stopped")

def build_docker():
    """Build Docker images"""
    print("🐳 Building Docker images...\n")
    
    print("Building backend image...")
    subprocess.run(["docker", "build", "-t", "documind-ai-backend:latest", "backend/"], check=True)
    
    print("\nBuilding frontend image...")
    subprocess.run(["docker", "build", "-t", "documind-ai-frontend:latest", "frontend/"], check=True)
    
    print("\n✅ Docker images built successfully!")

def docker_up():
    """Start Docker containers"""
    print("🐳 Starting Docker containers...\n")
    subprocess.run(["docker-compose", "up", "-d"], check=True)
    print("✅ Containers started!")
    print("Frontend: http://localhost:3000")
    print("Backend: http://localhost:8000")

def docker_down():
    """Stop Docker containers"""
    print("🛑 Stopping Docker containers...\n")
    subprocess.run(["docker-compose", "down"], check=True)
    print("✅ Containers stopped!")

def main():
    parser = argparse.ArgumentParser(description="DocuMind AI Development Tool")
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    subparsers.add_parser("setup", help="Setup development environment")
    subparsers.add_parser("start", help="Start development servers")
    subparsers.add_parser("docker-build", help="Build Docker images")
    subparsers.add_parser("docker-up", help="Start Docker containers")
    subparsers.add_parser("docker-down", help="Stop Docker containers")
    
    args = parser.parse_args()
    
    if args.command == "setup":
        setup_development()
    elif args.command == "start":
        start_development()
    elif args.command == "docker-build":
        build_docker()
    elif args.command == "docker-up":
        docker_up()
    elif args.command == "docker-down":
        docker_down()
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
