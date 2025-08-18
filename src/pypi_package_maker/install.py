#!/usr/bin/env python3
"""
Installation script for PyPI Package Maker

This script helps users install the required dependencies and set up
the PyPI Package Maker application.
"""

import sys
import subprocess
import pkg_resources
from pathlib import Path


def check_python_version():
    """Check if Python version is compatible"""
    min_version = (3, 7)
    current_version = sys.version_info[:2]

    print(f"Checking Python version... {sys.version}")

    if current_version < min_version:
        print(f"❌ Python {min_version[0]}.{min_version[1]}+ is required")
        print(f"   Current version: {current_version[0]}.{current_version[1]}")
        return False
    else:
        print(f"✅ Python version is compatible")
        return True


def check_pip():
    """Check if pip is available"""
    try:
        import pip
        print("✅ pip is available")
        return True
    except ImportError:
        print("❌ pip is not available")
        print("   Please install pip first")
        return False


def install_requirements():
    """Install required packages"""
    requirements_file = Path("requirements.txt")

    if not requirements_file.exists():
        print("❌ requirements.txt not found")
        return False

    print("📦 Installing required packages...")

    try:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ All packages installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install packages: {e}")
        return False


def check_installed_packages():
    """Check if all required packages are installed"""
    required_packages = [
        "wxPython", "build", "twine", "setuptools", "wheel", "PyInstaller"
    ]

    print("🔍 Checking installed packages...")

    missing_packages = []
    installed_packages = {
        pkg.project_name.lower(): pkg.version
        for pkg in pkg_resources.working_set
    }

    for package in required_packages:
        package_lower = package.lower()
        if package_lower in installed_packages:
            version = installed_packages[package_lower]
            print(f"✅ {package} ({version})")
        else:
            print(f"❌ {package} (missing)")
            missing_packages.append(package)

    return len(missing_packages) == 0


def test_wxpython():
    """Test if wxPython can be imported"""
    print("🧪 Testing wxPython import...")

    try:
        import wx
        print("✅ wxPython imported successfully")

        # Test creating a simple app
        app = wx.App(False)
        app.Destroy()
        print("✅ wxPython GUI test passed")
        return True

    except ImportError as e:
        print(f"❌ wxPython import failed: {e}")
        print("   This might be due to missing system dependencies")
        return False
    except Exception as e:
        print(f"❌ wxPython GUI test failed: {e}")
        return False


def create_desktop_shortcut():
    """Create a desktop shortcut (optional)"""
    try:
        desktop = Path.home() / "Desktop"
        if not desktop.exists():
            return False

        script_path = Path(__file__).parent / "main.py"

        if sys.platform == "win32":
            # Windows shortcut creation would require additional libraries
            return False
        elif sys.platform == "darwin":
            # macOS alias creation
            return False
        else:
            # Linux desktop entry
            desktop_file = desktop / "pypi-package-maker.desktop"
            desktop_content = f"""[Desktop Entry]
Name=PyPI Package Maker
Comment=GUI tool for creating and publishing Python packages
Exec=python3 "{script_path}"
Icon=text-x-python
Terminal=false
Type=Application
Categories=Development;
"""
            with open(desktop_file, 'w') as f:
                f.write(desktop_content)
            desktop_file.chmod(0o755)
            print("✅ Desktop shortcut created")
            return True

    except Exception as e:
        print(f"⚠️  Could not create desktop shortcut: {e}")
        return False


def install_main():
    """Main installation function"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Installation script for PyPI Package Maker',
        prog='install'
    )
    
    parser.add_argument('--check-only', action='store_true',
                       help='Only check system requirements, do not install')
    parser.add_argument('--no-shortcut', action='store_true',
                       help='Skip desktop shortcut creation')
    parser.add_argument('--force-install', action='store_true',
                       help='Force install requirements even if checks fail')
    parser.add_argument('--version', action='version',
                       version='PyPI Package Maker Installer 1.0.0')
    
    args = parser.parse_args()
    
    print("🚀 PyPI Package Maker Installation")
    print("=" * 40)
    print()

    # Check system requirements
    checks_passed = 0
    total_checks = 0

    # Python version check
    total_checks += 1
    if check_python_version():
        checks_passed += 1

    print()

    # pip check
    total_checks += 1
    if check_pip():
        checks_passed += 1

    print()

    # If check-only mode, stop here
    if args.check_only:
        print("📊 Check Summary")
        print("=" * 15)
        print(f"Checks passed: {checks_passed}/{total_checks}")
        return 0 if checks_passed == total_checks else 1

    # If basic checks pass, install requirements
    if checks_passed == total_checks or args.force_install:
        if install_requirements():
            checks_passed += 1
        total_checks += 1

        print()

        # Check installed packages
        if check_installed_packages():
            checks_passed += 1
        total_checks += 1

        print()

        # Test wxPython
        if test_wxpython():
            checks_passed += 1
        total_checks += 1

        print()

    # Summary
    print("📊 Installation Summary")
    print("=" * 25)
    print(f"Checks passed: {checks_passed}/{total_checks}")

    if checks_passed == total_checks:
        print("🎉 Installation completed successfully!")
        print()
        print("To start the application, run:")
        print("  python main.py")
        print("  python -m pypi_package_maker gui")
        print()

        # Optional desktop shortcut
        if not args.no_shortcut:
            try:
                response = input("Create desktop shortcut? (y/n): ").lower().strip()
                if response in ['y', 'yes']:
                    create_desktop_shortcut()
            except (KeyboardInterrupt, EOFError):
                print("\nSkipping desktop shortcut creation")

    else:
        print("❌ Installation incomplete")
        print("Please resolve the issues above and try again")
        if not args.force_install:
            print("Or use --force-install to install anyway")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(install_main())
