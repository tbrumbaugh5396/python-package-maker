"""
Package Builder Module - Creates Python package structures
"""

import os
import shutil
from pathlib import Path
from datetime import datetime


class PackageBuilder:

    def __init__(self):
        self.templates = self._load_templates()

    def _load_templates(self):
        """Load file templates for package creation"""
        return {
            'setup_py':
            '''"""
Setup script for {package_name}
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="{package_name}",
    version="{version}",
    author="{author}",
    author_email="{email}",
    description="{description}",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="{url}",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: {license} License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.7",
    install_requires=[
        # Add your dependencies here
    ],
    extras_require={{
        "dev": [
            "pytest>=7.0",
            "black>=22.0",
            "flake8>=4.0",
            "mypy>=0.950",
        ],
    }},
    entry_points={{
        "console_scripts": [
            "{package_name}={package_name}.cli:main",
        ],
    }},
)
''',
            'pyproject_toml':
            '''[build-system]
requires = ["setuptools>=45", "wheel", "setuptools_scm[toml]>=6.2"]
build-backend = "setuptools.build_meta"

[project]
name = "{package_name}"
version = "{version}"
authors = [
    {{name = "{author}", email = "{email}"}},
]
description = "{description}"
readme = "README.md"
license = {{text = "{license}"}}
requires-python = ">=3.7"
classifiers = [
    "Development Status :: 3 - Alpha",
    "Intended Audience :: Developers",
    "License :: OSI Approved :: {license} License",
    "Operating System :: OS Independent",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.7",
    "Programming Language :: Python :: 3.8",
    "Programming Language :: Python :: 3.9",
    "Programming Language :: Python :: 3.10",
    "Programming Language :: Python :: 3.11",
]
keywords = ["python", "package"]
dependencies = [
    # Add your dependencies here
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0",
    "black>=22.0",
    "flake8>=4.0",
    "mypy>=0.950",
]

[project.urls]
Homepage = "{url}"
Repository = "{url}"
Issues = "{url}/issues"

[project.scripts]
{package_name} = "{package_name}.cli:main"

[tool.setuptools.packages.find]
where = ["."]
include = ["{package_name}*"]

[tool.black]
line-length = 88
target-version = ['py37']

[tool.mypy]
python_version = "3.7"
warn_return_any = true
warn_unused_configs = true
disallow_untyped_defs = true
''',
            'readme_md':
            '''# {package_name}

{description}

## Installation

```bash
pip install {package_name}
```

## Usage

```python
import {package_name}

# Your usage examples here
```

## Development

### Setup

```bash
# Clone the repository
git clone {url}
cd {package_name}

# Install in development mode
pip install -e .[dev]
```

### Testing

```bash
pytest
```

### Code formatting

```bash
black {package_name}/
```

## License

This project is licensed under the {license} License - see the LICENSE file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Author

{author} ({email})

## Changelog

### {version} ({date})
- Initial release
''',
            'license_mit':
            '''MIT License

Copyright (c) {year} {author}

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
''',
            'package_init':
            '''"""
{package_name} - {description}

Author: {author}
Email: {email}
Version: {version}
"""

__version__ = "{version}"
__author__ = "{author}"
__email__ = "{email}"

# Import main functionality here
''',
            'main_module':
            '''"""
Main module for {package_name}
"""


class {class_name}:
    """Main class for {package_name}"""
    
    def __init__(self):
        self.version = "{version}"
        
    def hello(self):
        """Return a greeting message"""
        return f"Hello from {{self.__class__.__name__}}!"
        
    def get_version(self):
        """Return the version"""
        return self.version


def main():
    """Main function"""
    app = {class_name}()
    print(app.hello())
    print(f"Version: {{app.get_version()}}")


if __name__ == "__main__":
    main()
''',
            'cli_module':
            '''"""
Command line interface for {package_name}
"""

import argparse
import sys
from .main import {class_name}


def create_parser():
    """Create argument parser"""
    parser = argparse.ArgumentParser(
        description="{description}",
        prog="{package_name}"
    )
    
    parser.add_argument(
        "--version",
        action="version",
        version=f"{{parser.prog}} {version}"
    )
    
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose output"
    )
    
    return parser


def main():
    """Main CLI entry point"""
    parser = create_parser()
    args = parser.parse_args()
    
    if args.verbose:
        print("Verbose mode enabled")
    
    app = {class_name}()
    print(app.hello())
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
''',
            'test_main':
            '''"""
Tests for {package_name}
"""

import pytest
from {package_name}.main import {class_name}


class Test{class_name}:
    """Test cases for {class_name}"""
    
    def test_init(self):
        """Test initialization"""
        app = {class_name}()
        assert app.version == "{version}"
        
    def test_hello(self):
        """Test hello method"""
        app = {class_name}()
        result = app.hello()
        assert "Hello from" in result
        assert "{class_name}" in result
        
    def test_get_version(self):
        """Test get_version method"""
        app = {class_name}()
        assert app.get_version() == "{version}"


def test_module_import():
    """Test that the module can be imported"""
    import {package_name}
    assert hasattr({package_name}, "__version__")
    assert {package_name}.__version__ == "{version}"
''',
            'gitignore':
            '''# Byte-compiled / optimized / DLL files
__pycache__/
*.py[cod]
*$py.class

# C extensions
*.so

# Distribution / packaging
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
pip-wheel-metadata/
share/python-wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST

# PyInstaller
*.manifest
*.spec

# Installer logs
pip-log.txt
pip-delete-this-directory.txt

# Unit test / coverage reports
htmlcov/
.tox/
.nox/
.coverage
.coverage.*
.cache
nosetests.xml
coverage.xml
*.cover
*.py,cover
.hypothesis/
.pytest_cache/

# Translations
*.mo
*.pot

# Django stuff:
*.log
local_settings.py
db.sqlite3
db.sqlite3-journal

# Flask stuff:
instance/
.webassets-cache

# Scrapy stuff:
.scrapy

# Sphinx documentation
docs/_build/

# PyBuilder
target/

# Jupyter Notebook
.ipynb_checkpoints

# IPython
profile_default/
ipython_config.py

# pyenv
.python-version

# pipenv
Pipfile.lock

# PEP 582
__pypackages__/

# Celery stuff
celerybeat-schedule
celerybeat.pid

# SageMath parsed files
*.sage.py

# Environments
.env
.venv
env/
venv/
ENV/
env.bak/
venv.bak/

# Spyder project settings
.spyderproject
.spyproject

# Rope project settings
.ropeproject

# mkdocs documentation
/site

# mypy
.mypy_cache/
.dmypy.json
dmypy.json

# Pyre type checker
.pyre/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db
''',
            'manifest_in':
            '''include README.md
include LICENSE
include requirements.txt
recursive-include {package_name} *.py
recursive-exclude * __pycache__
recursive-exclude * *.py[co]
'''
        }

    def create_package(self, package_info, log_callback=None):
        """Create a complete package structure"""
        try:
            if not log_callback:
                log_callback = print

            # Validate required fields
            required_fields = [
                'name', 'version', 'author', 'email', 'description',
                'output_dir'
            ]
            for field in required_fields:
                if not package_info.get(field):
                    log_callback(f"Error: {field} is required")
                    return False

            package_name = package_info['name'].lower().replace('-', '_')
            output_dir = Path(package_info['output_dir'])
            package_dir = output_dir / package_name

            # Create directory structure
            log_callback(f"Creating package structure for '{package_name}'...")

            # Main package directory
            package_dir.mkdir(parents=True, exist_ok=True)

            # Package source directory
            source_dir = package_dir / package_name
            source_dir.mkdir(exist_ok=True)

            # Tests directory
            tests_dir = package_dir / "tests"
            tests_dir.mkdir(exist_ok=True)

            # Additional info for templates
            template_vars = {
                **package_info, 'package_name': package_name,
                'class_name': self._to_class_name(package_name),
                'year': datetime.now().year,
                'date': datetime.now().strftime('%Y-%m-%d')
            }

            # Create files
            log_callback("Creating setup.py...")
            self._create_file(
                package_dir / "setup.py",
                self.templates['setup_py'].format(**template_vars))

            log_callback("Creating pyproject.toml...")
            self._create_file(
                package_dir / "pyproject.toml",
                self.templates['pyproject_toml'].format(**template_vars))

            log_callback("Creating README.md...")
            self._create_file(
                package_dir / "README.md",
                self.templates['readme_md'].format(**template_vars))

            log_callback("Creating LICENSE...")
            license_template = self.templates.get(
                f'license_{template_vars["license"].lower()}',
                self.templates['license_mit'])
            self._create_file(package_dir / "LICENSE",
                              license_template.format(**template_vars))

            log_callback("Creating .gitignore...")
            self._create_file(
                package_dir / ".gitignore",
                self.templates['gitignore'].format(**template_vars))

            log_callback("Creating MANIFEST.in...")
            self._create_file(
                package_dir / "MANIFEST.in",
                self.templates['manifest_in'].format(**template_vars))

            # Package source files
            log_callback("Creating package __init__.py...")
            self._create_file(
                source_dir / "__init__.py",
                self.templates['package_init'].format(**template_vars))

            log_callback("Creating main module...")
            self._create_file(
                source_dir / "main.py",
                self.templates['main_module'].format(**template_vars))

            log_callback("Creating CLI module...")
            self._create_file(
                source_dir / "cli.py",
                self.templates['cli_module'].format(**template_vars))

            # Test files
            log_callback("Creating test files...")
            self._create_file(tests_dir / "__init__.py", "")
            self._create_file(
                tests_dir / "test_main.py",
                self.templates['test_main'].format(**template_vars))

            # Requirements file
            log_callback("Creating requirements.txt...")
            self._create_file(package_dir / "requirements.txt",
                              "# Add your dependencies here\n")

            log_callback(
                f"Package '{package_name}' created successfully in {package_dir}"
            )
            log_callback(f"\nNext steps:")
            log_callback(f"1. cd {package_dir}")
            log_callback(f"2. pip install -e .[dev]")
            log_callback(f"3. Edit the source files in {source_dir}/")
            log_callback(f"4. Run tests with: pytest")
            log_callback(f"5. Build package with: python -m build")

            return True

        except Exception as e:
            if log_callback:
                log_callback(f"Error creating package: {str(e)}")
            return False

    def _create_file(self, filepath, content):
        """Create a file with the given content"""
        filepath.parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)

    def _to_class_name(self, package_name):
        """Convert package name to class name"""
        # Remove underscores and hyphens, capitalize each word
        parts = package_name.replace('_', ' ').replace('-', ' ').split()
        return ''.join(word.capitalize() for word in parts)


def main():
    """Main function for standalone script usage"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Create Python package structure',
        prog='package_builder'
    )
    
    parser.add_argument('name', help='Package name')
    parser.add_argument('--version', default='0.1.0', help='Package version (default: 0.1.0)')
    parser.add_argument('--author', help='Package author name')
    parser.add_argument('--email', help='Author email address')
    parser.add_argument('--description', help='Package description')
    parser.add_argument('--url', help='Package URL (e.g., GitHub repository)')
    parser.add_argument('--license', default='MIT', 
                       choices=['MIT', 'Apache-2.0', 'GPL-3.0', 'BSD-3-Clause'],
                       help='License type (default: MIT)')
    parser.add_argument('--output-dir', default='.', 
                       help='Output directory (default: current directory)')
    
    args = parser.parse_args()
    
    # Validate required fields
    if not args.author:
        args.author = input("Author name: ").strip() or "Your Name"
    
    if not args.email:
        args.email = input("Author email: ").strip() or "your.email@example.com"
    
    if not args.description:
        args.description = input(f"Package description: ").strip() or f"A Python package called {args.name}"
    
    if not args.url:
        args.url = f"https://github.com/yourusername/{args.name}"
    
    # Create package info dictionary
    package_info = {
        'name': args.name,
        'version': args.version,
        'author': args.author,
        'email': args.email,
        'description': args.description,
        'url': args.url,
        'license': args.license,
        'output_dir': args.output_dir
    }
    
    # Create builder and create package
    builder = PackageBuilder()
    
    print("🚀 Creating Python package structure...")
    print(f"Package name: {args.name}")
    print(f"Version: {args.version}")
    print(f"Author: {args.author}")
    print(f"Email: {args.email}")
    print(f"Description: {args.description}")
    print(f"License: {args.license}")
    print(f"Output directory: {args.output_dir}")
    print()
    
    success = builder.create_package(package_info)
    
    if success:
        print("\n✅ Package structure created successfully!")
        print(f"\nNext steps:")
        print(f"1. cd {Path(args.output_dir) / args.name.lower().replace('-', '_')}")
        print(f"2. pip install -e .[dev]")
        print(f"3. Edit the source files")
        print(f"4. Run tests with: pytest")
        print(f"5. Build package with: python -m build")
        return 0
    else:
        print("\n❌ Failed to create package structure!")
        return 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
