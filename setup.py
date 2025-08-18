#!/usr/bin/env python3
"""
Setup script for PyPI Package Maker

This allows the package to be installed as:
    pip install -e .
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""

# Read requirements
requirements_path = Path(__file__).parent / "requirements.txt"
if requirements_path.exists():
    with open(requirements_path, 'r') as f:
        requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]
else:
    requirements = [
        'wxPython>=4.1.0',
        'PyInstaller>=5.0.0',
        'build>=0.8.0',
        'twine>=4.0.0',
        'setuptools>=45.0.0',
        'wheel>=0.37.0',
        'Pillow>=8.0.0'
    ]

setup(
    name="pypi-package-maker",
    version="1.0.0",
    author="PyPI Package Maker Team",
    author_email="",
    description="A comprehensive toolkit for creating and publishing Python packages",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-username/pypi-package-maker",
    package_dir={"": "src"},
    packages=find_packages(where="src"),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Software Development :: Build Tools",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: System :: Archiving :: Packaging",
        "Topic :: Software Development :: User Interfaces",
    ],
    python_requires=">=3.7",
    install_requires=requirements,
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "black>=22.0.0",
            "flake8>=4.0.0",
            "mypy>=0.950",
        ],
    },
    entry_points={
        "console_scripts": [
            "pypi-package-maker=pypi_package_maker.__main__:main",
            "package-builder=pypi_package_maker.package_builder:main",
            "executable-builder=pypi_package_maker.executable_builder:main",
            "pypi-publisher=pypi_package_maker.pypi_publisher:main",
            "requirements-generator=pypi_package_maker.requirements_generator:main",
        ],
        "gui_scripts": [
            "pypi-package-maker-gui=pypi_package_maker.main:main",
        ],
    },
    include_package_data=True,
    zip_safe=False,
    keywords="python package builder pypi publisher executable requirements setuptools packaging",
    project_urls={
        "Bug Reports": "https://github.com/your-username/pypi-package-maker/issues",
        "Source": "https://github.com/your-username/pypi-package-maker",
        "Documentation": "https://github.com/your-username/pypi-package-maker/blob/main/README.md",
    },
)
