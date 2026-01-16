"""
Setup script to initialize the Prospector project.

Run this after installing dependencies to set up the environment.
"""

import sys
from pathlib import Path

def main():
    """Initialize project structure and configuration."""
    print("🎯 Prospector Setup\n")
    print("=" * 50)
    
    # Import config to trigger directory creation
    print("\n1. Creating directories...")
    try:
        from config import settings
        settings.create_directories()
        print("   ✓ Created data directories")
        print(f"   ✓ Input:     {settings.input_path}")
        print(f"   ✓ Output:    {settings.output_path}")
        print(f"   ✓ Processed: {settings.processed_path}")
        print(f"   ✓ Logs:      logs/")
    except Exception as e:
        print(f"   ✗ Error creating directories: {e}")
        return False
    
    # Check for .env file
    print("\n2. Checking environment configuration...")
    env_file = Path(".env")
    env_example = Path(".env.example")
    
    if env_file.exists():
        print("   ✓ .env file already exists")
    elif env_example.exists():
        print("   ! .env file not found")
        create = input("   Create .env from .env.example? (y/n): ").lower()
        if create == 'y':
            env_file.write_text(env_example.read_text())
            print("   ✓ Created .env file")
        else:
            print("   - Skipped .env creation")
    else:
        print("   ! No .env.example found")
    
    # Verify imports
    print("\n3. Verifying dependencies...")
    required_modules = [
        'pandas', 'pydantic', 'typer', 'loguru', 
        'rich', 'requests', 'bs4'
    ]
    
    missing = []
    for module in required_modules:
        try:
            __import__(module)
            print(f"   ✓ {module}")
        except ImportError:
            print(f"   ✗ {module} (missing)")
            missing.append(module)
    
    if missing:
        print(f"\n   ⚠️  Missing modules: {', '.join(missing)}")
        print("   Run: pip install -r requirements.txt")
        return False
    
    # Test application
    print("\n4. Testing application...")
    try:
        from main import app
        print("   ✓ Application modules loaded successfully")
    except Exception as e:
        print(f"   ✗ Error loading application: {e}")
        return False
    
    # Success message
    print("\n" + "=" * 50)
    print("✅ Setup completed successfully!\n")
    print("Next steps:")
    print("  1. Review .env file and adjust settings if needed")
    print("  2. Run: python main.py info")
    print("  3. Create sample data: python main.py create-sample")
    print("  4. Read QUICKSTART.md for detailed usage\n")
    
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
