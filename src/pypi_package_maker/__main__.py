#!/usr/bin/env python3
"""
Command-line entry point for PyPI Package Maker

This module allows the package to be run as:
- python -m pypi_package_maker
- python -m pypi_package_maker <command>
"""

import sys
import argparse
from pathlib import Path

# Import our modules
try:
    # Try relative imports first (when run as part of package)
    from .package_builder import PackageBuilder
    from .pypi_publisher import PyPIPublisher
    from .requirements_generator import RequirementsGenerator
    from .executable_builder import ExecutableBuilder
    from .install import install_main
    from .main import PyPIPackageMakerApp
except ImportError:
    from package_builder import PackageBuilder
    from executable_builder import ExecutableBuilder
    from pypi_publisher import PyPIPublisher
    from requirements_generator import RequirementsGenerator
    from install import install_main
    from main import PyPIPackageMakerApp


def create_parser():
    """Create the argument parser"""
    parser = argparse.ArgumentParser(
        prog='pypi_package_maker',
        description='A comprehensive toolkit for creating and publishing Python packages'
    )

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # GUI command (default)
    gui_parser = subparsers.add_parser('gui', help='Launch the GUI application')

    # Package creation command
    create_parser = subparsers.add_parser('create', help='Create a new package structure')
    create_parser.add_argument('name', help='Package name')
    create_parser.add_argument('--version', default='0.1.0', help='Package version')
    create_parser.add_argument('--author', help='Package author')
    create_parser.add_argument('--email', help='Author email')
    create_parser.add_argument('--description', help='Package description')
    create_parser.add_argument('--output-dir', default='.', help='Output directory')

    # Requirements generation command
    req_parser = subparsers.add_parser('requirements', help='Generate requirements.txt')
    req_parser.add_argument('--project-dir', default='.', help='Project directory')
    req_parser.add_argument('--freeze', action='store_true', help='Freeze versions with ==')
    req_parser.add_argument('--dev', action='store_true', help='Include dev dependencies')

    # Build executable command
    build_parser = subparsers.add_parser('build-exe', help='Build executable with PyInstaller')
    build_parser.add_argument('script', help='Main script file')
    build_parser.add_argument('--output-dir', help='Output directory')
    build_parser.add_argument('--one-file', action='store_true', help='Create single file executable')
    build_parser.add_argument('--no-console', action='store_true', help='Hide console window')
    build_parser.add_argument('--icon', help='Icon file path')

    # Install command
    install_parser = subparsers.add_parser('install', help='Install dependencies and setup')

    return parser


def cmd_create_package(args):
    """Handle package creation command"""
    builder = PackageBuilder()

    package_info = {
        'name': args.name,
        'version': args.version,
        'author': args.author or 'Your Name',
        'email': args.email or 'your.email@example.com',
        'description': args.description or f'A Python package called {args.name}',
        'url': f'https://github.com/yourusername/{args.name}',
        'license': 'MIT',
        'output_dir': args.output_dir
    }

    success = builder.create_package(package_info)
    if success:
        print(f"✅ Package '{args.name}' created successfully!")
        return 0
    else:
        print(f"❌ Failed to create package '{args.name}'")
        return 1


def cmd_generate_requirements(args):
    """Handle requirements generation command"""
    generator = RequirementsGenerator()

    success = generator.generate_requirements(
        args.project_dir,
        freeze_versions=args.freeze,
        include_dev=args.dev
    )

    if success:
        print("✅ requirements.txt generated successfully!")
        return 0
    else:
        print("❌ Failed to generate requirements.txt")
        return 1


def cmd_build_executable(args):
    """Handle executable building command"""
    builder = ExecutableBuilder()

    options = {
        'script': args.script,
        'output_dir': args.output_dir,
        'one_file': args.one_file,
        'no_console': args.no_console,
        'icon': args.icon
    }

    success = builder.build_executable(options)
    if success:
        print("✅ Executable built successfully!")
        return 0
    else:
        print("❌ Failed to build executable")
        return 1


def cmd_install(args):
    """Handle installation command"""
    try:
        # Import and run the install module
        from . import install
        return install.install_main()
    except ImportError:
        print("❌ Install module not found")
        return 1


def cmd_gui(args):
    """Handle GUI launch command"""
    try:
        # Import and run the main GUI
        #from . import main
        PyPIPackageMakerApp().MainLoop()
        return 0
    except ImportError as e:
        print(f"❌ GUI dependencies not available: {e}")
        print("Try installing wxPython: pip install wxPython")
        return 1
    except Exception as e:
        print(f"❌ Error launching GUI: {e}")
        return 1


def _main():
    """Main entry point"""
    parser = create_parser()

    # If no arguments provided, show help
    if len(sys.argv) == 1:
        parser.print_help()
        return 0

    args = parser.parse_args()

    # Route to appropriate command handler
    if args.command == 'create':
        return cmd_create_package(args)
    elif args.command == 'requirements':
        return cmd_generate_requirements(args)
    elif args.command == 'build-exe':
        return cmd_build_executable(args)
    elif args.command == 'install':
        return cmd_install(args)
    elif args.command == 'gui':
        return cmd_gui(args)
    else:
        # Default to GUI if no command specified
        return cmd_gui(args)


if __name__ == "__main__":
    sys.exit(_main())
