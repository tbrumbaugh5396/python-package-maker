"""
PyPI Package Maker - A comprehensive toolkit for creating and publishing Python packages

This package provides tools for:
- Creating Python package structures
- Building executables with PyInstaller
- Publishing packages to PyPI
- Generating requirements.txt files
- Installing and setting up development environments
"""

__version__ = "1.0.0"
__author__ = "PyPI Package Maker Team"

# Import main classes for easy access
from .package_builder import PackageBuilder
from .executable_builder import ExecutableBuilder
from .pypi_publisher import PyPIPublisher
from .requirements_generator import RequirementsGenerator

# Make main classes available at package level
__all__ = [
    'PackageBuilder',
    'ExecutableBuilder', 
    'PyPIPublisher',
    'RequirementsGenerator'
]
