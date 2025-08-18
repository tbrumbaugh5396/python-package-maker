"""
PyPI Publisher Module - Handles building and uploading packages to PyPI
"""

import os
import subprocess
import sys
from pathlib import Path


class PyPIPublisher:

    def __init__(self):
        self.repositories = {
            'pypi': 'https://upload.pypi.org/legacy/',
            'testpypi': 'https://test.pypi.org/legacy/'
        }

    def build_distribution(self, package_dir, log_callback=None):
        """Build distribution packages (wheel and source)"""
        try:
            if not log_callback:
                log_callback = print

            package_path = Path(package_dir)
            if not package_path.exists():
                log_callback(
                    f"Error: Package directory '{package_dir}' does not exist")
                return False

            # Check for setup.py or pyproject.toml
            has_setup_py = (package_path / "setup.py").exists()
            has_pyproject = (package_path / "pyproject.toml").exists()

            if not has_setup_py and not has_pyproject:
                log_callback(
                    "Error: No setup.py or pyproject.toml found in package directory"
                )
                return False

            log_callback(
                f"Building distribution for package in: {package_dir}")

            # Change to package directory
            original_cwd = os.getcwd()
            os.chdir(package_dir)

            try:
                # Install build tools if needed
                log_callback("Checking build dependencies...")
                self._ensure_build_tools_installed(log_callback)

                # Clean previous builds
                log_callback("Cleaning previous builds...")
                self._clean_build_dirs(log_callback)

                # Build the package
                if has_pyproject:
                    log_callback("Building with python -m build...")
                    result = self._run_command([sys.executable, "-m", "build"],
                                               log_callback)
                else:
                    log_callback("Building with setup.py...")
                    # Build source distribution
                    result1 = self._run_command(
                        [sys.executable, "setup.py", "sdist"], log_callback)
                    # Build wheel
                    result2 = self._run_command(
                        [sys.executable, "setup.py", "bdist_wheel"],
                        log_callback)
                    result = result1 and result2

                if result:
                    log_callback("Distribution built successfully!")
                    self._list_built_files(log_callback)
                    return True
                else:
                    log_callback("Distribution build failed!")
                    return False

            finally:
                os.chdir(original_cwd)

        except Exception as e:
            if log_callback:
                log_callback(f"Error building distribution: {str(e)}")
            return False

    def upload_to_pypi(self,
                       package_dir,
                       repository,
                       username,
                       password,
                       log_callback=None):
        """Upload package to PyPI or Test PyPI"""
        try:
            if not log_callback:
                log_callback = print

            package_path = Path(package_dir)
            dist_path = package_path / "dist"

            if not dist_path.exists() or not any(dist_path.glob("*")):
                log_callback(
                    "Error: No distribution files found. Build the package first."
                )
                return False

            # Install twine if needed
            log_callback("Checking upload dependencies...")
            self._ensure_upload_tools_installed(log_callback)

            # Get repository URL
            repo_url = self.repositories.get(repository)
            if not repo_url:
                log_callback(f"Error: Unknown repository '{repository}'")
                return False

            log_callback(f"Uploading to {repository} ({repo_url})...")

            # Change to package directory
            original_cwd = os.getcwd()
            os.chdir(package_dir)

            try:
                # Prepare twine command
                cmd = [
                    sys.executable, "-m", "twine", "upload",
                    "--repository-url", repo_url, "--username", username,
                    "--password", password, "dist/*"
                ]

                log_callback("Running twine upload...")
                result = self._run_command(cmd,
                                           log_callback,
                                           hide_password=True)

                if result:
                    log_callback(
                        f"Package uploaded successfully to {repository}!")
                    if repository == "testpypi":
                        log_callback("You can install it with:")
                        log_callback(
                            f"pip install --index-url https://test.pypi.org/simple/ YOUR_PACKAGE_NAME"
                        )
                    else:
                        log_callback("You can install it with:")
                        log_callback(f"pip install YOUR_PACKAGE_NAME")
                    return True
                else:
                    log_callback("Upload failed!")
                    return False

            finally:
                os.chdir(original_cwd)

        except Exception as e:
            if log_callback:
                log_callback(f"Error uploading to PyPI: {str(e)}")
            return False

    def check_package(self, package_dir, log_callback=None):
        """Check package with twine before uploading"""
        try:
            if not log_callback:
                log_callback = print

            package_path = Path(package_dir)
            dist_path = package_path / "dist"

            if not dist_path.exists() or not any(dist_path.glob("*")):
                log_callback(
                    "Error: No distribution files found. Build the package first."
                )
                return False

            log_callback("Checking package with twine...")

            # Change to package directory
            original_cwd = os.getcwd()
            os.chdir(package_dir)

            try:
                # Run twine check
                cmd = [sys.executable, "-m", "twine", "check", "dist/*"]
                result = self._run_command(cmd, log_callback)

                if result:
                    log_callback("Package check passed!")
                    return True
                else:
                    log_callback("Package check failed!")
                    return False

            finally:
                os.chdir(original_cwd)

        except Exception as e:
            if log_callback:
                log_callback(f"Error checking package: {str(e)}")
            return False

    def _ensure_build_tools_installed(self, log_callback):
        """Ensure build tools are installed"""
        try:
            # Check if build is installed
            subprocess.check_call([sys.executable, "-c", "import build"],
                                  stdout=subprocess.DEVNULL,
                                  stderr=subprocess.DEVNULL)
        except subprocess.CalledProcessError:
            log_callback("Installing build tools...")
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", "build"])

    def _ensure_upload_tools_installed(self, log_callback):
        """Ensure upload tools are installed"""
        try:
            # Check if twine is installed
            subprocess.check_call([sys.executable, "-c", "import twine"],
                                  stdout=subprocess.DEVNULL,
                                  stderr=subprocess.DEVNULL)
        except subprocess.CalledProcessError:
            log_callback("Installing twine...")
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", "twine"])

    def _clean_build_dirs(self, log_callback):
        """Clean build directories"""
        import shutil

        dirs_to_clean = ["build", "dist", "*.egg-info"]
        for pattern in dirs_to_clean:
            if pattern.endswith("*"):
                # Handle glob patterns
                import glob
                for path in glob.glob(pattern):
                    if os.path.isdir(path):
                        log_callback(f"Removing {path}...")
                        shutil.rmtree(path, ignore_errors=True)
            else:
                if os.path.exists(pattern):
                    log_callback(f"Removing {pattern}...")
                    if os.path.isdir(pattern):
                        shutil.rmtree(pattern, ignore_errors=True)
                    else:
                        os.remove(pattern)

    def _list_built_files(self, log_callback):
        """List files in dist directory"""
        dist_path = Path("dist")
        if dist_path.exists():
            log_callback("\nBuilt files:")
            for file in dist_path.glob("*"):
                size = file.stat().st_size
                log_callback(f"  {file.name} ({self._format_size(size)})")

    def _format_size(self, size_bytes):
        """Format file size in human readable format"""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        else:
            return f"{size_bytes / (1024 * 1024):.1f} MB"

    def _run_command(self, cmd, log_callback, hide_password=False):
        """Run a command and log output"""
        try:
            # Log command (hide password if needed)
            if hide_password:
                safe_cmd = cmd.copy()
                for i, arg in enumerate(safe_cmd):
                    if i > 0 and safe_cmd[i - 1] in ["--password", "-p"]:
                        safe_cmd[i] = "***"
                log_callback(f"Running: {' '.join(safe_cmd)}")
            else:
                log_callback(f"Running: {' '.join(cmd)}")

            # Run command
            process = subprocess.Popen(cmd,
                                       stdout=subprocess.PIPE,
                                       stderr=subprocess.STDOUT,
                                       universal_newlines=True,
                                       bufsize=1)

            # Stream output
            for line in process.stdout:
                log_callback(line.rstrip())

            process.wait()

            if process.returncode == 0:
                log_callback("Command completed successfully")
                return True
            else:
                log_callback(
                    f"Command failed with return code {process.returncode}")
                return False

        except Exception as e:
            log_callback(f"Error running command: {str(e)}")
            return False


def main():
    """Main function for standalone script usage"""
    import argparse
    import getpass
    
    parser = argparse.ArgumentParser(
        description='Build and upload Python packages to PyPI',
        prog='pypi_publisher'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Build command
    build_parser = subparsers.add_parser('build', help='Build distribution packages')
    build_parser.add_argument('package_dir', help='Package directory to build')
    
    # Upload command
    upload_parser = subparsers.add_parser('upload', help='Upload packages to PyPI')
    upload_parser.add_argument('package_dir', help='Package directory containing dist/')
    upload_parser.add_argument('--repository', 
                              choices=['pypi', 'testpypi'], 
                              default='testpypi',
                              help='Repository to upload to (default: testpypi)')
    upload_parser.add_argument('--username', help='PyPI username')
    upload_parser.add_argument('--password', help='PyPI password/token')
    
    # Check command
    check_parser = subparsers.add_parser('check', help='Check package before uploading')
    check_parser.add_argument('package_dir', help='Package directory containing dist/')
    
    # Build and upload command
    build_upload_parser = subparsers.add_parser('build-upload', help='Build and upload packages')
    build_upload_parser.add_argument('package_dir', help='Package directory to build and upload')
    build_upload_parser.add_argument('--repository', 
                                     choices=['pypi', 'testpypi'], 
                                     default='testpypi',
                                     help='Repository to upload to (default: testpypi)')
    build_upload_parser.add_argument('--username', help='PyPI username')
    build_upload_parser.add_argument('--password', help='PyPI password/token')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    # Create publisher
    publisher = PyPIPublisher()
    
    if args.command == 'build':
        print(f"🚀 Building distribution for package in: {args.package_dir}")
        success = publisher.build_distribution(args.package_dir)
        
        if success:
            print("✅ Distribution built successfully!")
            return 0
        else:
            print("❌ Failed to build distribution!")
            return 1
    
    elif args.command == 'check':
        print(f"🔍 Checking package in: {args.package_dir}")
        success = publisher.check_package(args.package_dir)
        
        if success:
            print("✅ Package check passed!")
            return 0
        else:
            print("❌ Package check failed!")
            return 1
    
    elif args.command in ['upload', 'build-upload']:
        # Get credentials if not provided
        username = args.username
        password = args.password
        
        if not username:
            username = input("PyPI username: ").strip()
        
        if not password:
            password = getpass.getpass("PyPI password/token: ")
        
        if not username or not password:
            print("❌ Username and password are required!")
            return 1
        
        # Build first if needed
        if args.command == 'build-upload':
            print(f"🚀 Building distribution for package in: {args.package_dir}")
            build_success = publisher.build_distribution(args.package_dir)
            
            if not build_success:
                print("❌ Failed to build distribution!")
                return 1
            
            print("✅ Distribution built successfully!")
            print()
        
        # Upload
        print(f"📤 Uploading to {args.repository}...")
        success = publisher.upload_to_pypi(
            args.package_dir,
            args.repository,
            username,
            password
        )
        
        if success:
            print("✅ Package uploaded successfully!")
            if args.repository == 'testpypi':
                print("\n📝 You can install your package with:")
                print("pip install --index-url https://test.pypi.org/simple/ YOUR_PACKAGE_NAME")
            else:
                print("\n📝 You can install your package with:")
                print("pip install YOUR_PACKAGE_NAME")
            return 0
        else:
            print("❌ Failed to upload package!")
            return 1
    
    return 0


if __name__ == "__main__":
    import sys
    sys.exit(main())
