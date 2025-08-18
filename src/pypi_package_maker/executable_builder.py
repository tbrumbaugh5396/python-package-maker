"""
Executable Builder Module - Builds executables using PyInstaller
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path


class ExecutableBuilder:

    def __init__(self):
        self.pyinstaller_options = {
            'onefile': '--onefile',
            'onedir': '--onedir',
            'windowed': '--windowed',
            'console': '--console',
            'noconsole': '--noconsole',
            'clean': '--clean',
            'noconfirm': '--noconfirm'
        }

    def build_executable(self, options, log_callback=None):
        """Build executable from Python script"""
        try:
            if not log_callback:
                log_callback = print

            # Validate required options
            if not options.get('script'):
                log_callback("Error: Main script path is required")
                return False

            script_path = Path(options['script'])
            if not script_path.exists():
                log_callback(
                    f"Error: Script file '{script_path}' does not exist")
                return False

            # Install PyInstaller if needed
            log_callback("Checking PyInstaller installation...")
            self._ensure_pyinstaller_installed(log_callback)

            # Prepare build command
            cmd = self._build_command(options, log_callback)

            # Get working directory
            work_dir = script_path.parent
            original_cwd = os.getcwd()

            try:
                os.chdir(work_dir)

                # Clean previous builds if requested
                if options.get('clean_build', True):
                    self._clean_previous_builds(script_path.stem, log_callback)

                # Run PyInstaller
                log_callback(f"Building executable with PyInstaller...")
                log_callback(f"Working directory: {work_dir}")

                success = self._run_command(cmd, log_callback)

                if success:
                    self._post_build_tasks(options, script_path, log_callback)
                    return True
                else:
                    log_callback("Executable build failed!")
                    return False

            finally:
                os.chdir(original_cwd)

        except Exception as e:
            if log_callback:
                log_callback(f"Error building executable: {str(e)}")
            return False

    def _ensure_pyinstaller_installed(self, log_callback):
        """Ensure PyInstaller is installed"""
        try:
            # Check if PyInstaller is installed
            subprocess.check_call([sys.executable, "-c", "import PyInstaller"],
                                  stdout=subprocess.DEVNULL,
                                  stderr=subprocess.DEVNULL)
            log_callback("PyInstaller is already installed")
        except subprocess.CalledProcessError:
            log_callback("Installing PyInstaller...")
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", "PyInstaller"])
            log_callback("PyInstaller installed successfully")

    def _build_command(self, options, log_callback):
        """Build PyInstaller command from options"""
        cmd = [sys.executable, "-m", "PyInstaller"]

        # Basic options
        cmd.extend(["--noconfirm", "--clean"])

        # One file vs one directory
        if options.get('one_file', False):
            cmd.append("--onefile")
            log_callback("Building as single file executable")
        else:
            cmd.append("--onedir")
            log_callback("Building as directory bundle")

        # Console vs windowed
        if options.get('no_console', False):
            cmd.append("--noconsole")
            log_callback("Building without console window")
        else:
            cmd.append("--console")
            log_callback("Building with console window")

        # Output directory
        if options.get('output_dir'):
            output_dir = Path(options['output_dir'])
            cmd.extend(["--distpath", str(output_dir)])
            log_callback(f"Output directory: {output_dir}")
        else:
            log_callback("Using default output directory: dist/")

        # Icon
        if options.get('icon'):
            icon_path = Path(options['icon'])
            if icon_path.exists():
                cmd.extend(["--icon", str(icon_path)])
                log_callback(f"Using icon: {icon_path}")
            else:
                log_callback(
                    f"Warning: Icon file '{icon_path}' not found, skipping")

        # Name (use script name without extension)
        script_name = Path(options['script']).stem
        cmd.extend(["--name", script_name])

        # Additional paths (for finding modules)
        script_dir = Path(options['script']).parent
        cmd.extend(["--paths", str(script_dir)])

        # Hidden imports (common ones for GUI apps)
        if options.get('add_common_imports', True):
            hidden_imports = self._get_common_hidden_imports()
            for imp in hidden_imports:
                cmd.extend(["--hidden-import", imp])

        # Main script (must be last)
        cmd.append(str(options['script']))

        return cmd

    def _get_common_hidden_imports(self):
        """Get list of common hidden imports that might be needed"""
        return [
            "pkg_resources.py2_warn",
            "pkg_resources.markers",
            "packaging.version",
            "packaging.specifiers",
            "packaging.requirements",
        ]

    def _clean_previous_builds(self, script_name, log_callback):
        """Clean previous build artifacts"""
        dirs_to_clean = ["build", "dist", "__pycache__"]
        files_to_clean = [f"{script_name}.spec"]

        for dirname in dirs_to_clean:
            if os.path.exists(dirname):
                log_callback(f"Removing {dirname}/")
                shutil.rmtree(dirname, ignore_errors=True)

        for filename in files_to_clean:
            if os.path.exists(filename):
                log_callback(f"Removing {filename}")
                os.remove(filename)

    def _post_build_tasks(self, options, script_path, log_callback):
        """Perform post-build tasks"""
        script_name = script_path.stem

        # Determine output location
        if options.get('output_dir'):
            dist_dir = Path(options['output_dir'])
        else:
            dist_dir = script_path.parent / "dist"

        if options.get('one_file', False):
            executable_name = script_name
            if sys.platform == "win32":
                executable_name += ".exe"
            executable_path = dist_dir / executable_name
        else:
            executable_dir = dist_dir / script_name
            executable_name = script_name
            if sys.platform == "win32":
                executable_name += ".exe"
            executable_path = executable_dir / executable_name

        # Check if build was successful
        if executable_path.exists():
            size = executable_path.stat().st_size
            log_callback(f"✓ Executable created: {executable_path}")
            log_callback(f"  Size: {self._format_size(size)}")

            # Try to get version info if possible
            try:
                if not options.get('one_file', False):
                    # For directory builds, list main files
                    exe_dir = executable_path.parent
                    main_files = list(
                        exe_dir.glob("*"))[:10]  # Limit to first 10
                    log_callback(
                        f"  Directory contains {len(list(exe_dir.glob('*')))} files"
                    )

            except Exception:
                pass

            log_callback("Build completed successfully!")
            log_callback(f"You can run the executable: {executable_path}")

        else:
            log_callback("Warning: Expected executable not found after build")

        # List all files in dist directory
        if dist_dir.exists():
            log_callback(f"\nContents of {dist_dir}:")
            for item in dist_dir.iterdir():
                if item.is_file():
                    size = item.stat().st_size
                    log_callback(
                        f"  📄 {item.name} ({self._format_size(size)})")
                elif item.is_dir():
                    count = len(list(item.iterdir()))
                    log_callback(f"  📁 {item.name}/ ({count} items)")

    def create_spec_file(self, options, log_callback=None):
        """Create a PyInstaller spec file for advanced customization"""
        try:
            if not log_callback:
                log_callback = print

            script_path = Path(options['script'])
            spec_file = script_path.parent / f"{script_path.stem}.spec"

            spec_content = self._generate_spec_content(options)

            with open(spec_file, 'w', encoding='utf-8') as f:
                f.write(spec_content)

            log_callback(f"Spec file created: {spec_file}")
            log_callback(
                "You can edit this file to customize the build process")
            log_callback("Then build with: pyinstaller your_script.spec")

            return True

        except Exception as e:
            if log_callback:
                log_callback(f"Error creating spec file: {str(e)}")
            return False

    def _generate_spec_content(self, options):
        """Generate content for PyInstaller spec file"""
        script_path = Path(options['script'])
        script_name = script_path.stem

        # Basic template
        spec_template = f'''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['{script_path.name}'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports={self._get_common_hidden_imports()},
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)
'''

        if options.get('one_file', False):
            spec_template += f'''
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='{script_name}',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console={not options.get('no_console', False)},
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
'''
            if options.get('icon'):
                spec_template += f"    icon='{options['icon']}',\n"
            spec_template += ")\n"
        else:
            spec_template += f'''
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='{script_name}',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console={not options.get('no_console', False)},
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
'''
            if options.get('icon'):
                spec_template += f"    icon='{options['icon']}',\n"
            spec_template += ")\n"

            spec_template += f'''
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='{script_name}',
)
'''

        return spec_template

    def _format_size(self, size_bytes):
        """Format file size in human readable format"""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        else:
            return f"{size_bytes / (1024 * 1024):.1f} MB"

    def _run_command(self, cmd, log_callback):
        """Run a command and log output"""
        try:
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
                log_callback("PyInstaller completed successfully")
                return True
            else:
                log_callback(
                    f"PyInstaller failed with return code {process.returncode}"
                )
                return False

        except Exception as e:
            log_callback(f"Error running PyInstaller: {str(e)}")
            return False

    def get_system_info(self):
        """Get system information for troubleshooting"""
        info = {
            'platform':
            sys.platform,
            'python_version':
            sys.version,
            'architecture':
            ', '.join(os.uname()) if hasattr(os, 'uname') else 'Windows'
        }

        try:
            import PyInstaller
            info['pyinstaller_version'] = PyInstaller.__version__
        except ImportError:
            info['pyinstaller_version'] = 'Not installed'

        return info


def main():
    """Main function for standalone script usage"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Build executable from Python script using PyInstaller',
        prog='executable_builder'
    )
    
    parser.add_argument('script', help='Path to the main Python script')
    parser.add_argument('--output-dir', help='Output directory for the executable')
    parser.add_argument('--one-file', action='store_true', 
                       help='Create a single file executable')
    parser.add_argument('--no-console', action='store_true',
                       help='Hide console window (Windows only)')
    parser.add_argument('--icon', help='Path to icon file (.ico on Windows)')
    parser.add_argument('--clean', action='store_true', default=True,
                       help='Clean previous builds (default: True)')
    
    args = parser.parse_args()
    
    # Validate script file
    script_path = Path(args.script)
    if not script_path.exists():
        print(f"❌ Error: Script file '{args.script}' does not exist")
        return 1
    
    # Create options dictionary
    options = {
        'script': args.script,
        'one_file': args.one_file,
        'no_console': args.no_console,
        'clean_build': args.clean,
    }
    
    if args.output_dir:
        options['output_dir'] = args.output_dir
    
    if args.icon:
        options['icon'] = args.icon
    
    # Create builder and build executable
    builder = ExecutableBuilder()
    
    print("🚀 Building executable with PyInstaller...")
    print(f"Script: {args.script}")
    print(f"One file: {'Yes' if args.one_file else 'No'}")
    print(f"No console: {'Yes' if args.no_console else 'No'}")
    print(f"Output directory: {args.output_dir or 'dist/'}")
    print()
    
    success = builder.build_executable(options)
    
    if success:
        print("\n✅ Executable built successfully!")
        return 0
    else:
        print("\n❌ Failed to build executable!")
        return 1


if __name__ == "__main__":
    sys.exit(main())
