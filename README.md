# PyPI Package Maker

A comprehensive GUI tool for creating, building, and publishing Python packages to PyPI and Test PyPI. Built with wxPython for a modern, cross-platform experience.

## Features

### 🏗️ Package Creation
- **Complete Package Structure**: Automatically generates a professional Python package structure
- **Multiple Build Systems**: Supports both `setup.py` and `pyproject.toml` configurations
- **Template Files**: Creates README.md, LICENSE, .gitignore, MANIFEST.in, and test files
- **Configurable Metadata**: Easy forms for package name, version, author, description, and more

### 📦 PyPI Publishing
- **Dual Repository Support**: Publish to both PyPI (pypi.org) and Test PyPI (test.pypi.org)
- **Build Management**: Integrated building of source distributions and wheels
- **Credential Management**: Secure handling of PyPI credentials
- **Upload Verification**: Built-in package checking before upload

### 📋 Requirements Management
- **Dependency Scanning**: Automatically scan Python files for import statements
- **Smart Mapping**: Maps import names to correct package names (e.g., `cv2` → `opencv-python`)
- **Version Control**: Option to freeze or use minimum versions
- **Standard Library Detection**: Filters out built-in Python modules

### 🚀 Executable Building
- **PyInstaller Integration**: Build standalone executables from Python scripts
- **Flexible Options**: Support for single-file or directory distributions
- **Cross-Platform**: Works on Windows, macOS, and Linux
- **GUI/Console Options**: Choose between windowed and console applications
- **Custom Icons**: Add custom icons to your executables

## Installation

### Prerequisites
- Python 3.7 or higher
- pip package manager

### Install Dependencies

```bash
# Clone or download this project
cd pypi-package-maker

# Install required packages
pip install -r requirements.txt
```

### Run the Application

```bash
python main.py
```

## Usage Guide

### 1. Creating a New Package

1. **Open the "Create Package" tab**
2. **Fill in package details**:
   - Package Name: Your package name (e.g., `my-awesome-package`)
   - Version: Starting version (e.g., `0.1.0`)
   - Author: Your name
   - Author Email: Your email address
   - Description: Brief description of your package
   - URL: Project homepage or repository URL
   - License: Choose from common licenses (MIT, Apache-2.0, etc.)
   - Output Directory: Where to create the package

3. **Click "Create Package Structure"**

The tool will create:
```
my-awesome-package/
├── my_awesome_package/
│   ├── __init__.py
│   ├── main.py
│   └── cli.py
├── tests/
│   ├── __init__.py
│   └── test_main.py
├── setup.py
├── pyproject.toml
├── README.md
├── LICENSE
├── requirements.txt
├── .gitignore
└── MANIFEST.in
```

### 2. Publishing to PyPI

1. **Open the "Publish to PyPI" tab**
2. **Configure settings**:
   - Repository: Choose PyPI or Test PyPI
   - Package Directory: Path to your package
   - Username: Your PyPI username
   - Password: Your PyPI password or API token

3. **Build and Upload**:
   - Click "Build Distribution" to create wheel and source distributions
   - Click "Upload to PyPI" to publish (or "Build & Upload" for both)

### 3. Generating requirements.txt

1. **Open the "Requirements.txt" tab**
2. **Select project directory**
3. **Configure options**:
   - Include development dependencies
   - Freeze versions (use `==` instead of `>=`)
4. **Click "Scan Dependencies"** to analyze your code
5. **Click "Generate requirements.txt"** to create the file

### 4. Building Executables

1. **Open the "Build Executable" tab**
2. **Configure build options**:
   - Main Script: Your main Python file
   - Output Directory: Where to save the executable
   - One File: Create a single executable file
   - No Console: Hide console window (for GUI apps)
   - Custom Icon: Add an icon to your executable

3. **Click "Build Executable"**

## Project Structure

```
pypi-package-maker/
├── main.py                    # Main GUI application
├── package_builder.py         # Package creation logic
├── pypi_publisher.py          # PyPI publishing functionality
├── requirements_generator.py  # Dependency scanning and requirements.txt generation
├── executable_builder.py      # PyInstaller integration
├── requirements.txt           # Project dependencies
└── README.md                 # This file
```

## Dependencies

- **wxPython**: Modern GUI framework
- **build**: Modern Python package builder
- **twine**: PyPI upload tool
- **PyInstaller**: Executable builder
- **setuptools & wheel**: Package building tools
- **packaging**: Version and requirement parsing

## Tips and Best Practices

### Package Creation
- Use descriptive package names that aren't already taken on PyPI
- Follow semantic versioning (e.g., 1.0.0, 1.1.0, 2.0.0)
- Write clear, informative descriptions
- Include proper license information

### Publishing
- **Always test on Test PyPI first** before publishing to the main PyPI
- Use API tokens instead of passwords for better security
- Check your package with `twine check` before uploading

### Requirements Management
- Review generated requirements.txt files manually
- Remove unnecessary dependencies
- Pin versions for production deployments
- Use virtual environments for isolation

### Executable Building
- Test executables on the target platform
- Include all necessary files and data
- Consider file size when choosing one-file vs directory mode
- Test on different machines without Python installed

## Troubleshooting

### Common Issues

**"Package already exists" error**:
- Check if the package name is already taken on PyPI
- Use a different, unique name

**"Import errors" in executable**:
- Add missing dependencies to hidden imports
- Include data files if your package uses them

**"Permission denied" during upload**:
- Check your PyPI credentials
- Ensure you have upload permissions for the package

**GUI doesn't start**:
- Ensure wxPython is properly installed
- Check Python version compatibility (3.7+)

### Getting Help

1. Check the output logs in each tab for detailed error messages
2. Verify all required fields are filled
3. Test with a simple package first
4. Check file permissions and paths

## License

This project is open source. See individual package licenses for their respective terms.

## Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

## Author

Created to simplify the Python package development and distribution process. 