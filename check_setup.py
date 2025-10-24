"""
Simple test script to verify AI Traffic Intelligence System setup
"""

import sys
import importlib

def check_dependencies():
    """Check if all required dependencies are installed"""
    print("🔍 Checking dependencies...\n")
    
    required_packages = [
        ('cv2', 'opencv-python'),
        ('ultralytics', 'ultralytics'),
        ('numpy', 'numpy'),
        ('fastapi', 'fastapi'),
        ('uvicorn', 'uvicorn'),
        ('scipy', 'scipy'),
        ('PIL', 'Pillow')
    ]
    
    missing_packages = []
    
    for module_name, package_name in required_packages:
        try:
            importlib.import_module(module_name)
            print(f"✅ {package_name} is installed")
        except ImportError:
            print(f"❌ {package_name} is NOT installed")
            missing_packages.append(package_name)
    
    if missing_packages:
        print(f"\n⚠️  Missing packages: {', '.join(missing_packages)}")
        print("Please install them using: pip install -r requirements.txt")
        return False
    else:
        print("\n✅ All dependencies are installed!")
        return True

def check_files():
    """Check if all required files exist"""
    print("\n🔍 Checking project files...\n")
    
    required_files = [
        'app.py',
        'detection.py',
        'tracking.py',
        'spatial_mapping.py',
        'heatmap.py',
        'adaptive_threshold.py',
        'config.py',
        'frontend/index.html',
        'frontend/script.js',
        'requirements.txt',
        'README.md'
    ]
    
    missing_files = []
    
    for file_path in required_files:
        try:
            with open(file_path, 'r'):
                print(f"✅ {file_path} exists")
        except FileNotFoundError:
            print(f"❌ {file_path} is missing")
            missing_files.append(file_path)
    
    if missing_files:
        print(f"\n⚠️  Missing files: {', '.join(missing_files)}")
        return False
    else:
        print("\n✅ All required files are present!")
        return True

def main():
    """Run all checks"""
    print("=" * 60)
    print("🚀 AI Traffic Intelligence System - Setup Check")
    print("=" * 60)
    
    deps_ok = check_dependencies()
    files_ok = check_files()
    
    print("\n" + "=" * 60)
    
    if deps_ok and files_ok:
        print("✅ Setup is complete! You can now run: python app.py")
        print("=" * 60)
        return 0
    else:
        print("❌ Setup is incomplete. Please fix the issues above.")
        print("=" * 60)
        return 1

if __name__ == "__main__":
    sys.exit(main())

