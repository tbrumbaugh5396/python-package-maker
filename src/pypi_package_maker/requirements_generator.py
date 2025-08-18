"""
Requirements Generator Module - Scans dependencies and generates requirements.txt
"""

import ast
import os
import sys
import subprocess
import pkg_resources
from pathlib import Path
from collections import defaultdict
import re


class RequirementsGenerator:

    def __init__(self):
        self.stdlib_modules = self._get_stdlib_modules()
        self.common_mappings = self._get_common_mappings()

    def _get_stdlib_modules(self):
        """Get list of standard library modules"""
        # This is a simplified list - in practice you might use a more comprehensive approach
        stdlib_modules = {
            'os', 'sys', 'json', 'xml', 'urllib', 'http', 'email', 'html',
            'collections', 'itertools', 'functools', 'operator', 'pathlib',
            'datetime', 'time', 'calendar', 'hashlib', 'hmac', 'secrets',
            'random', 'statistics', 'math', 'decimal', 'fractions', 'numbers',
            're', 'string', 'textwrap', 'unicodedata', 'stringprep', 'struct',
            'codecs', 'types', 'copy', 'pprint', 'reprlib', 'enum', 'io',
            'pickle', 'copyreg', 'shelve', 'marshal', 'dbm', 'sqlite3', 'zlib',
            'gzip', 'bz2', 'lzma', 'zipfile', 'tarfile', 'csv', 'configparser',
            'netrc', 'xdrlib', 'plistlib', 'threading', 'multiprocessing',
            'concurrent', 'subprocess', 'sched', 'queue', 'socket', 'ssl',
            'select', 'selectors', 'asyncio', 'asynchat', 'asyncore', 'signal',
            'mmap', 'ctypes', 'array', 'weakref', 'gc', 'inspect', 'site',
            'importlib', 'keyword', 'pkgutil', 'modulefinder', 'runpy',
            'parser', 'ast', 'symtable', 'symbol', 'token', 'tokenize',
            'tabnanny', 'pyclbr', 'py_compile', 'compileall', 'dis',
            'pickletools', 'distutils', 'venv', 'zipapp', 'formatter',
            'argparse', 'getopt', 'logging', 'getpass', 'curses', 'platform',
            'errno', 'ctypes', 'fcntl', 'pipes', 'resource', 'nis', 'syslog',
            'optparse', 'shlex', 'subprocess', 'threading', 'dummy_threading',
            '_thread', 'warnings', 'traceback', 'linecache', 'pdb', 'trace',
            'timeit', 'profile', 'cProfile', 'pstats', 'unittest', 'doctest',
            'test', 'bdb', 'faulthandler'
        }
        return stdlib_modules

    def _get_common_mappings(self):
        """Get mappings from import names to package names"""
        return {
            'cv2': 'opencv-python',
            'PIL': 'Pillow',
            'sklearn': 'scikit-learn',
            'yaml': 'PyYAML',
            'bs4': 'beautifulsoup4',
            'dateutil': 'python-dateutil',
            'jwt': 'PyJWT',
            'OpenSSL': 'pyOpenSSL',
            'psycopg2': 'psycopg2-binary',
            'MySQLdb': 'mysqlclient',
            'pygame': 'pygame',
            'wx': 'wxPython',
            'tkinter': None,  # Built-in
            'turtle': None,  # Built-in
        }

    def scan_dependencies(self, project_dir, include_dev=False):
        """Scan Python files for import statements and detect dependencies"""
        project_path = Path(project_dir)
        if not project_path.exists():
            raise ValueError(
                f"Project directory '{project_dir}' does not exist")

        imports = set()

        # Find all Python files
        python_files = []
        for pattern in ["**/*.py"]:
            python_files.extend(project_path.glob(pattern))

        # Parse each Python file
        for py_file in python_files:
            # Skip files in certain directories
            if any(
                    part.startswith('.')
                    or part in ['__pycache__', 'build', 'dist']
                    for part in py_file.parts):
                continue

            try:
                file_imports = self._extract_imports_from_file(py_file)
                imports.update(file_imports)
            except Exception as e:
                # Skip files that can't be parsed
                print(f"Warning: Could not parse {py_file}: {e}")
                continue

        # Filter and map imports to package names
        dependencies = {}
        installed_packages = self._get_installed_packages()

        for imp in imports:
            package_name = self._map_import_to_package(imp)
            if package_name and package_name in installed_packages:
                dependencies[package_name] = installed_packages[package_name]

        return dependencies

    def _extract_imports_from_file(self, file_path):
        """Extract import statements from a Python file"""
        imports = set()

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            tree = ast.parse(content)

            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.add(alias.name.split('.')[0])
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        imports.add(node.module.split('.')[0])

        except Exception as e:
            # Try regex fallback for files that can't be parsed
            imports.update(self._extract_imports_with_regex(file_path))

        return imports

    def _extract_imports_with_regex(self, file_path):
        """Fallback method to extract imports using regex"""
        imports = set()

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Match import statements
            import_pattern = r'^(?:from\s+(\S+)\s+import|import\s+(\S+))'

            for line in content.split('\n'):
                line = line.strip()
                if line.startswith('#'):
                    continue

                match = re.match(import_pattern, line)
                if match:
                    module = match.group(1) or match.group(2)
                    if module:
                        imports.add(module.split('.')[0])

        except Exception:
            pass

        return imports

    def _get_installed_packages(self):
        """Get list of installed packages with versions"""
        try:
            result = subprocess.run([sys.executable, '-m', 'pip', 'freeze'],
                                    capture_output=True,
                                    text=True)

            packages = {}
            for line in result.stdout.split('\n'):
                line = line.strip()
                if line and '==' in line:
                    name, version = line.split('==', 1)
                    packages[name] = version

            return packages

        except Exception:
            # Fallback using pkg_resources
            packages = {}
            for dist in pkg_resources.working_set:
                packages[dist.project_name] = dist.version
            return packages

    def _map_import_to_package(self, import_name):
        """Map import name to package name"""
        # Check if it's a standard library module
        if import_name in self.stdlib_modules:
            return None

        # Check common mappings
        if import_name in self.common_mappings:
            return self.common_mappings[import_name]

        # For most packages, the import name is the package name
        return import_name

    def generate_requirements(self,
                              project_dir,
                              freeze_versions=True,
                              include_dev=False):
        """Generate requirements.txt file"""
        try:
            dependencies = self.scan_dependencies(project_dir, include_dev)

            project_path = Path(project_dir)
            requirements_file = project_path / "requirements.txt"

            lines = []

            # Add header comment
            lines.append("# Requirements for this project")
            lines.append(
                "# Generated automatically - you may need to edit this file")
            lines.append("")

            # Sort dependencies alphabetically
            for package in sorted(dependencies.keys()):
                version = dependencies[package]
                if freeze_versions:
                    lines.append(f"{package}=={version}")
                else:
                    lines.append(f"{package}>={version}")

            # Write requirements file
            with open(requirements_file, 'w', encoding='utf-8') as f:
                f.write('\n'.join(lines))

            return True

        except Exception as e:
            print(f"Error generating requirements: {e}")
            return False

    def create_dev_requirements(self, project_dir):
        """Create requirements-dev.txt with development dependencies"""
        try:
            project_path = Path(project_dir)
            dev_requirements_file = project_path / "requirements-dev.txt"

            dev_packages = [
                "pytest>=7.0.0", "pytest-cov>=4.0.0", "black>=22.0.0",
                "flake8>=4.0.0", "mypy>=0.950", "pre-commit>=2.20.0",
                "sphinx>=5.0.0", "sphinx-rtd-theme>=1.0.0", "twine>=4.0.0",
                "build>=0.8.0"
            ]

            lines = [
                "# Development requirements",
                "# Install with: pip install -r requirements-dev.txt", "",
                "# Include main requirements", "-r requirements.txt", "",
                "# Development tools"
            ]

            lines.extend(dev_packages)

            with open(dev_requirements_file, 'w', encoding='utf-8') as f:
                f.write('\n'.join(lines))

            return True

        except Exception as e:
            print(f"Error creating dev requirements: {e}")
            return False

    def update_setup_py_requirements(self, project_dir):
        """Update install_requires in setup.py based on requirements.txt"""
        try:
            project_path = Path(project_dir)
            setup_file = project_path / "setup.py"
            requirements_file = project_path / "requirements.txt"

            if not setup_file.exists() or not requirements_file.exists():
                return False

            # Read requirements
            with open(requirements_file, 'r', encoding='utf-8') as f:
                requirements = [
                    line.strip() for line in f
                    if line.strip() and not line.strip().startswith('#')
                ]

            # Read setup.py
            with open(setup_file, 'r', encoding='utf-8') as f:
                setup_content = f.read()

            # Update install_requires
            # This is a simple replacement - in practice you might want more sophisticated parsing
            install_requires_str = ',\n        '.join(f'"{req}"'
                                                      for req in requirements)

            # Replace install_requires section
            pattern = r'install_requires\s*=\s*\[([^\]]*)\]'
            replacement = f'install_requires=[\n        {install_requires_str}\n    ]'

            updated_content = re.sub(pattern,
                                     replacement,
                                     setup_content,
                                     flags=re.DOTALL)

            # Write back to setup.py
            with open(setup_file, 'w', encoding='utf-8') as f:
                f.write(updated_content)

            return True

        except Exception as e:
            print(f"Error updating setup.py: {e}")
            return False


def main():
    """Main function for standalone script usage"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Generate requirements.txt from Python project dependencies',
        prog='requirements_generator'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Generate requirements command
    generate_parser = subparsers.add_parser('generate', help='Generate requirements.txt file')
    generate_parser.add_argument('--project-dir', default='.', 
                                help='Project directory to scan (default: current directory)')
    generate_parser.add_argument('--freeze', action='store_true',
                                help='Freeze versions with == instead of >=')
    generate_parser.add_argument('--dev', action='store_true',
                                help='Include development dependencies')
    
    # Scan command
    scan_parser = subparsers.add_parser('scan', help='Scan and display dependencies without generating file')
    scan_parser.add_argument('--project-dir', default='.', 
                            help='Project directory to scan (default: current directory)')
    scan_parser.add_argument('--dev', action='store_true',
                            help='Include development dependencies')
    
    # Create dev requirements command
    dev_parser = subparsers.add_parser('create-dev', help='Create requirements-dev.txt file')
    dev_parser.add_argument('--project-dir', default='.', 
                           help='Project directory (default: current directory)')
    
    # Update setup.py command
    update_parser = subparsers.add_parser('update-setup', help='Update setup.py with requirements')
    update_parser.add_argument('--project-dir', default='.', 
                              help='Project directory (default: current directory)')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    # Create generator
    generator = RequirementsGenerator()
    
    if args.command == 'scan':
        print(f"🔍 Scanning dependencies in: {Path(args.project_dir).resolve()}")
        
        try:
            dependencies = generator.scan_dependencies(args.project_dir, args.dev)
            
            if dependencies:
                print(f"\n✅ Found {len(dependencies)} dependencies:")
                print("-" * 50)
                for package, version in sorted(dependencies.items()):
                    print(f"{package:30} {version}")
                print("-" * 50)
            else:
                print("ℹ️  No external dependencies found")
            
            return 0
        except Exception as e:
            print(f"❌ Error scanning dependencies: {e}")
            return 1
    
    elif args.command == 'generate':
        print(f"🚀 Generating requirements.txt for: {Path(args.project_dir).resolve()}")
        print(f"Freeze versions: {'Yes' if args.freeze else 'No'}")
        print(f"Include dev deps: {'Yes' if args.dev else 'No'}")
        
        success = generator.generate_requirements(
            args.project_dir,
            freeze_versions=args.freeze,
            include_dev=args.dev
        )
        
        if success:
            req_file = Path(args.project_dir) / "requirements.txt"
            print(f"✅ requirements.txt generated successfully: {req_file.resolve()}")
            
            # Show contents
            try:
                with open(req_file, 'r') as f:
                    lines = f.readlines()
                print(f"\n📄 Generated {len([l for l in lines if l.strip() and not l.startswith('#')])} requirements:")
                print("-" * 50)
                for line in lines:
                    if line.strip() and not line.startswith('#'):
                        print(line.strip())
                print("-" * 50)
            except Exception:
                pass
            
            return 0
        else:
            print("❌ Failed to generate requirements.txt!")
            return 1
    
    elif args.command == 'create-dev':
        print(f"🚀 Creating requirements-dev.txt for: {Path(args.project_dir).resolve()}")
        
        success = generator.create_dev_requirements(args.project_dir)
        
        if success:
            dev_file = Path(args.project_dir) / "requirements-dev.txt"
            print(f"✅ requirements-dev.txt created successfully: {dev_file.resolve()}")
            return 0
        else:
            print("❌ Failed to create requirements-dev.txt!")
            return 1
    
    elif args.command == 'update-setup':
        print(f"🚀 Updating setup.py with requirements from: {Path(args.project_dir).resolve()}")
        
        success = generator.update_setup_py_requirements(args.project_dir)
        
        if success:
            setup_file = Path(args.project_dir) / "setup.py"
            print(f"✅ setup.py updated successfully: {setup_file.resolve()}")
            return 0
        else:
            print("❌ Failed to update setup.py!")
            return 1
    
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
