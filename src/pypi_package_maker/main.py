#!/usr/bin/env python3
"""
PyPI Package Maker - A GUI tool for creating and publishing Python packages
"""

import wx
import os
import sys
import threading
from pathlib import Path

# Import our custom modules - handle both standalone and package usage
try:
    # Try relative imports first (when run as part of package)
    from .package_builder import PackageBuilder
    from .pypi_publisher import PyPIPublisher
    from .requirements_generator import RequirementsGenerator
    from .executable_builder import ExecutableBuilder
except ImportError:
    # Fall back to absolute imports (when run as standalone script)
    from package_builder import PackageBuilder
    from pypi_publisher import PyPIPublisher
    from requirements_generator import RequirementsGenerator
    from executable_builder import ExecutableBuilder


class MainFrame(wx.Frame):

    def __init__(self):
        super().__init__(None, title="PyPI Package Maker", size=(900, 700))

        # Initialize components
        self.package_builder = PackageBuilder()
        self.pypi_publisher = PyPIPublisher()
        self.requirements_generator = RequirementsGenerator()
        self.executable_builder = ExecutableBuilder()

        # Set up the UI
        self.init_ui()
        self.Center()

    def init_ui(self):
        """Initialize the user interface"""
        # Create menu bar
        self.create_menu_bar()

        # Create main panel with notebook (tabs)
        main_panel = wx.Panel(self)
        main_sizer = wx.BoxSizer(wx.VERTICAL)

        # Create notebook for tabs
        self.notebook = wx.Notebook(main_panel)

        # Create tabs
        self.create_package_tab()
        self.create_publish_tab()
        self.create_requirements_tab()
        self.create_executable_tab()

        main_sizer.Add(self.notebook, 1, wx.EXPAND | wx.ALL, 5)
        main_panel.SetSizer(main_sizer)

        # Status bar
        self.CreateStatusBar()
        self.SetStatusText("Ready")

    def create_menu_bar(self):
        """Create the menu bar"""
        menubar = wx.MenuBar()

        # File menu
        file_menu = wx.Menu()
        file_menu.Append(wx.ID_NEW, "&New Project\tCtrl+N",
                         "Create a new package project")
        file_menu.Append(wx.ID_OPEN, "&Open Project\tCtrl+O",
                         "Open existing project")
        file_menu.AppendSeparator()
        file_menu.Append(wx.ID_EXIT, "E&xit\tCtrl+Q", "Exit the application")

        # Help menu
        help_menu = wx.Menu()
        help_menu.Append(wx.ID_ABOUT, "&About", "About PyPI Package Maker")

        menubar.Append(file_menu, "&File")
        menubar.Append(help_menu, "&Help")

        self.SetMenuBar(menubar)

        # Bind menu events
        self.Bind(wx.EVT_MENU, self.on_new_project, id=wx.ID_NEW)
        self.Bind(wx.EVT_MENU, self.on_open_project, id=wx.ID_OPEN)
        self.Bind(wx.EVT_MENU, self.on_exit, id=wx.ID_EXIT)
        self.Bind(wx.EVT_MENU, self.on_about, id=wx.ID_ABOUT)

    def create_package_tab(self):
        """Create the package creation tab"""
        panel = wx.Panel(self.notebook)
        sizer = wx.BoxSizer(wx.VERTICAL)

        # Title
        title = wx.StaticText(panel, label="Create Python Package")
        title_font = title.GetFont()
        title_font.PointSize += 2
        title_font = title_font.Bold()
        title.SetFont(title_font)
        sizer.Add(title, 0, wx.ALL, 10)

        # Form fields
        form_sizer = wx.FlexGridSizer(8, 2, 10, 10)
        form_sizer.AddGrowableCol(1, 1)

        # Package name
        form_sizer.Add(wx.StaticText(panel, label="Package Name:"), 0,
                       wx.ALIGN_CENTER_VERTICAL)
        self.package_name = wx.TextCtrl(panel)
        form_sizer.Add(self.package_name, 1, wx.EXPAND)

        # Version
        form_sizer.Add(wx.StaticText(panel, label="Version:"), 0,
                       wx.ALIGN_CENTER_VERTICAL)
        self.package_version = wx.TextCtrl(panel, value="0.1.0")
        form_sizer.Add(self.package_version, 1, wx.EXPAND)

        # Author
        form_sizer.Add(wx.StaticText(panel, label="Author:"), 0,
                       wx.ALIGN_CENTER_VERTICAL)
        self.package_author = wx.TextCtrl(panel)
        form_sizer.Add(self.package_author, 1, wx.EXPAND)

        # Email
        form_sizer.Add(wx.StaticText(panel, label="Author Email:"), 0,
                       wx.ALIGN_CENTER_VERTICAL)
        self.package_email = wx.TextCtrl(panel)
        form_sizer.Add(self.package_email, 1, wx.EXPAND)

        # Description
        form_sizer.Add(wx.StaticText(panel, label="Description:"), 0,
                       wx.ALIGN_CENTER_VERTICAL)
        self.package_description = wx.TextCtrl(panel)
        form_sizer.Add(self.package_description, 1, wx.EXPAND)

        # URL
        form_sizer.Add(wx.StaticText(panel, label="URL:"), 0,
                       wx.ALIGN_CENTER_VERTICAL)
        self.package_url = wx.TextCtrl(panel)
        form_sizer.Add(self.package_url, 1, wx.EXPAND)

        # License
        form_sizer.Add(wx.StaticText(panel, label="License:"), 0,
                       wx.ALIGN_CENTER_VERTICAL)
        self.package_license = wx.ComboBox(
            panel,
            choices=["MIT", "Apache-2.0", "GPL-3.0", "BSD-3-Clause", "Custom"],
            style=wx.CB_DROPDOWN)
        self.package_license.SetValue("MIT")
        form_sizer.Add(self.package_license, 1, wx.EXPAND)

        # Output directory
        form_sizer.Add(wx.StaticText(panel, label="Output Directory:"), 0,
                       wx.ALIGN_CENTER_VERTICAL)
        dir_sizer = wx.BoxSizer(wx.HORIZONTAL)
        self.output_dir = wx.TextCtrl(panel, value=str(Path.cwd()))
        dir_button = wx.Button(panel, label="Browse...")
        dir_button.Bind(wx.EVT_BUTTON, self.on_browse_output_dir)
        dir_sizer.Add(self.output_dir, 1, wx.EXPAND | wx.RIGHT, 5)
        dir_sizer.Add(dir_button, 0)
        form_sizer.Add(dir_sizer, 1, wx.EXPAND)

        sizer.Add(form_sizer, 0, wx.EXPAND | wx.ALL, 10)

        # Buttons
        button_sizer = wx.BoxSizer(wx.HORIZONTAL)
        create_button = wx.Button(panel, label="Create Package Structure")
        create_button.Bind(wx.EVT_BUTTON, self.on_create_package)
        button_sizer.Add(create_button, 0, wx.ALL, 5)

        sizer.Add(button_sizer, 0, wx.ALIGN_CENTER | wx.ALL, 10)

        # Output log
        log_label = wx.StaticText(panel, label="Output:")
        sizer.Add(log_label, 0, wx.LEFT | wx.TOP, 10)
        self.package_log = wx.TextCtrl(panel,
                                       style=wx.TE_MULTILINE | wx.TE_READONLY)
        sizer.Add(self.package_log, 1, wx.EXPAND | wx.ALL, 10)

        panel.SetSizer(sizer)
        self.notebook.AddPage(panel, "Create Package")

    def create_publish_tab(self):
        """Create the PyPI publishing tab"""
        panel = wx.Panel(self.notebook)
        sizer = wx.BoxSizer(wx.VERTICAL)

        # Title
        title = wx.StaticText(panel, label="Publish to PyPI")
        title_font = title.GetFont()
        title_font.PointSize += 2
        title_font = title_font.Bold()
        title.SetFont(title_font)
        sizer.Add(title, 0, wx.ALL, 10)

        # Repository selection
        repo_sizer = wx.BoxSizer(wx.HORIZONTAL)
        repo_sizer.Add(wx.StaticText(panel, label="Repository:"), 0,
                       wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 10)
        self.repository = wx.ComboBox(
            panel,
            choices=["PyPI (pypi.org)", "Test PyPI (test.pypi.org)"],
            style=wx.CB_READONLY)
        self.repository.SetSelection(1)  # Default to Test PyPI
        repo_sizer.Add(self.repository, 1, wx.EXPAND)
        sizer.Add(repo_sizer, 0, wx.EXPAND | wx.ALL, 10)

        # Package directory
        dir_sizer = wx.BoxSizer(wx.HORIZONTAL)
        dir_sizer.Add(wx.StaticText(panel, label="Package Directory:"), 0,
                      wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 10)
        self.publish_dir = wx.TextCtrl(panel)
        dir_button = wx.Button(panel, label="Browse...")
        dir_button.Bind(wx.EVT_BUTTON, self.on_browse_publish_dir)
        dir_sizer.Add(self.publish_dir, 1, wx.EXPAND | wx.RIGHT, 5)
        dir_sizer.Add(dir_button, 0)
        sizer.Add(dir_sizer, 0, wx.EXPAND | wx.ALL, 10)

        # Credentials
        cred_box = wx.StaticBoxSizer(wx.VERTICAL, panel, "Credentials")
        cred_form = wx.FlexGridSizer(2, 2, 10, 10)
        cred_form.AddGrowableCol(1, 1)

        cred_form.Add(wx.StaticText(panel, label="Username:"), 0,
                      wx.ALIGN_CENTER_VERTICAL)
        self.pypi_username = wx.TextCtrl(panel)
        cred_form.Add(self.pypi_username, 1, wx.EXPAND)

        cred_form.Add(wx.StaticText(panel, label="Password/Token:"), 0,
                      wx.ALIGN_CENTER_VERTICAL)
        self.pypi_password = wx.TextCtrl(panel, style=wx.TE_PASSWORD)
        cred_form.Add(self.pypi_password, 1, wx.EXPAND)

        cred_box.Add(cred_form, 1, wx.EXPAND | wx.ALL, 10)
        sizer.Add(cred_box, 0, wx.EXPAND | wx.ALL, 10)

        # Buttons
        button_sizer = wx.BoxSizer(wx.HORIZONTAL)
        build_button = wx.Button(panel, label="Build Distribution")
        upload_button = wx.Button(panel, label="Upload to PyPI")
        build_upload_button = wx.Button(panel, label="Build & Upload")

        build_button.Bind(wx.EVT_BUTTON, self.on_build_distribution)
        upload_button.Bind(wx.EVT_BUTTON, self.on_upload_to_pypi)
        build_upload_button.Bind(wx.EVT_BUTTON, self.on_build_and_upload)

        button_sizer.Add(build_button, 0, wx.ALL, 5)
        button_sizer.Add(upload_button, 0, wx.ALL, 5)
        button_sizer.Add(build_upload_button, 0, wx.ALL, 5)

        sizer.Add(button_sizer, 0, wx.ALIGN_CENTER | wx.ALL, 10)

        # Output log
        log_label = wx.StaticText(panel, label="Output:")
        sizer.Add(log_label, 0, wx.LEFT | wx.TOP, 10)
        self.publish_log = wx.TextCtrl(panel,
                                       style=wx.TE_MULTILINE | wx.TE_READONLY)
        sizer.Add(self.publish_log, 1, wx.EXPAND | wx.ALL, 10)

        panel.SetSizer(sizer)
        self.notebook.AddPage(panel, "Publish to PyPI")

    def create_requirements_tab(self):
        """Create the requirements.txt generation tab"""
        panel = wx.Panel(self.notebook)
        sizer = wx.BoxSizer(wx.VERTICAL)

        # Title
        title = wx.StaticText(panel, label="Generate requirements.txt")
        title_font = title.GetFont()
        title_font.PointSize += 2
        title_font = title_font.Bold()
        title.SetFont(title_font)
        sizer.Add(title, 0, wx.ALL, 10)

        # Project directory
        dir_sizer = wx.BoxSizer(wx.HORIZONTAL)
        dir_sizer.Add(wx.StaticText(panel, label="Project Directory:"), 0,
                      wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 10)
        self.req_project_dir = wx.TextCtrl(panel, value=str(Path.cwd()))
        dir_button = wx.Button(panel, label="Browse...")
        dir_button.Bind(wx.EVT_BUTTON, self.on_browse_req_dir)
        dir_sizer.Add(self.req_project_dir, 1, wx.EXPAND | wx.RIGHT, 5)
        dir_sizer.Add(dir_button, 0)
        sizer.Add(dir_sizer, 0, wx.EXPAND | wx.ALL, 10)

        # Options
        options_box = wx.StaticBoxSizer(wx.VERTICAL, panel, "Options")
        self.include_dev_deps = wx.CheckBox(
            panel, label="Include development dependencies")
        self.freeze_versions = wx.CheckBox(
            panel, label="Freeze versions (use == instead of >=)")
        self.freeze_versions.SetValue(True)

        options_box.Add(self.include_dev_deps, 0, wx.ALL, 5)
        options_box.Add(self.freeze_versions, 0, wx.ALL, 5)
        sizer.Add(options_box, 0, wx.EXPAND | wx.ALL, 10)

        # Buttons
        button_sizer = wx.BoxSizer(wx.HORIZONTAL)
        scan_button = wx.Button(panel, label="Scan Dependencies")
        generate_button = wx.Button(panel, label="Generate requirements.txt")

        scan_button.Bind(wx.EVT_BUTTON, self.on_scan_dependencies)
        generate_button.Bind(wx.EVT_BUTTON, self.on_generate_requirements)

        button_sizer.Add(scan_button, 0, wx.ALL, 5)
        button_sizer.Add(generate_button, 0, wx.ALL, 5)

        sizer.Add(button_sizer, 0, wx.ALIGN_CENTER | wx.ALL, 10)

        # Dependencies list
        deps_label = wx.StaticText(panel, label="Found Dependencies:")
        sizer.Add(deps_label, 0, wx.LEFT | wx.TOP, 10)
        self.dependencies_list = wx.ListCtrl(panel,
                                             style=wx.LC_REPORT
                                             | wx.LC_SINGLE_SEL)
        self.dependencies_list.AppendColumn("Package", width=200)
        self.dependencies_list.AppendColumn("Version", width=100)
        self.dependencies_list.AppendColumn("Required", width=100)
        sizer.Add(self.dependencies_list, 1, wx.EXPAND | wx.ALL, 10)

        panel.SetSizer(sizer)
        self.notebook.AddPage(panel, "Requirements.txt")

    def create_executable_tab(self):
        """Create the executable building tab"""
        panel = wx.Panel(self.notebook)
        sizer = wx.BoxSizer(wx.VERTICAL)

        # Title
        title = wx.StaticText(panel, label="Build Executable")
        title_font = title.GetFont()
        title_font.PointSize += 2
        title_font = title_font.Bold()
        title.SetFont(title_font)
        sizer.Add(title, 0, wx.ALL, 10)

        # Script file
        script_sizer = wx.BoxSizer(wx.HORIZONTAL)
        script_sizer.Add(wx.StaticText(panel, label="Main Script:"), 0,
                         wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 10)
        self.main_script = wx.TextCtrl(panel)
        script_button = wx.Button(panel, label="Browse...")
        script_button.Bind(wx.EVT_BUTTON, self.on_browse_main_script)
        script_sizer.Add(self.main_script, 1, wx.EXPAND | wx.RIGHT, 5)
        script_sizer.Add(script_button, 0)
        sizer.Add(script_sizer, 0, wx.EXPAND | wx.ALL, 10)

        # Output options
        output_box = wx.StaticBoxSizer(wx.VERTICAL, panel, "Output Options")

        # Output directory
        out_dir_sizer = wx.BoxSizer(wx.HORIZONTAL)
        out_dir_sizer.Add(wx.StaticText(panel, label="Output Directory:"), 0,
                          wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 10)
        self.exe_output_dir = wx.TextCtrl(panel,
                                          value=str(Path.cwd() / "dist"))
        out_dir_button = wx.Button(panel, label="Browse...")
        out_dir_button.Bind(wx.EVT_BUTTON, self.on_browse_exe_output)
        out_dir_sizer.Add(self.exe_output_dir, 1, wx.EXPAND | wx.RIGHT, 5)
        out_dir_sizer.Add(out_dir_button, 0)
        output_box.Add(out_dir_sizer, 0, wx.EXPAND | wx.ALL, 5)

        # Options
        self.one_file = wx.CheckBox(panel,
                                    label="One file executable (--onefile)")
        self.no_console = wx.CheckBox(panel,
                                      label="No console window (--noconsole)")
        self.add_icon = wx.CheckBox(panel, label="Add custom icon")

        output_box.Add(self.one_file, 0, wx.ALL, 5)
        output_box.Add(self.no_console, 0, wx.ALL, 5)
        output_box.Add(self.add_icon, 0, wx.ALL, 5)

        # Icon file
        icon_sizer = wx.BoxSizer(wx.HORIZONTAL)
        icon_sizer.Add(wx.StaticText(panel, label="Icon File:"), 0,
                       wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 10)
        self.icon_file = wx.TextCtrl(panel)
        icon_button = wx.Button(panel, label="Browse...")
        icon_button.Bind(wx.EVT_BUTTON, self.on_browse_icon)
        icon_sizer.Add(self.icon_file, 1, wx.EXPAND | wx.RIGHT, 5)
        icon_sizer.Add(icon_button, 0)
        output_box.Add(icon_sizer, 0, wx.EXPAND | wx.ALL, 5)

        sizer.Add(output_box, 0, wx.EXPAND | wx.ALL, 10)

        # Buttons
        button_sizer = wx.BoxSizer(wx.HORIZONTAL)
        build_exe_button = wx.Button(panel, label="Build Executable")
        build_exe_button.Bind(wx.EVT_BUTTON, self.on_build_executable)
        button_sizer.Add(build_exe_button, 0, wx.ALL, 5)

        sizer.Add(button_sizer, 0, wx.ALIGN_CENTER | wx.ALL, 10)

        # Output log
        log_label = wx.StaticText(panel, label="Output:")
        sizer.Add(log_label, 0, wx.LEFT | wx.TOP, 10)
        self.exe_log = wx.TextCtrl(panel,
                                   style=wx.TE_MULTILINE | wx.TE_READONLY)
        sizer.Add(self.exe_log, 1, wx.EXPAND | wx.ALL, 10)

        panel.SetSizer(sizer)
        self.notebook.AddPage(panel, "Build Executable")

    # Event handlers
    def on_new_project(self, event):
        """Handle new project menu item"""
        # Clear all fields
        self.package_name.Clear()
        self.package_version.SetValue("0.1.0")
        self.package_author.Clear()
        self.package_email.Clear()
        self.package_description.Clear()
        self.package_url.Clear()
        self.package_log.Clear()
        self.SetStatusText("New project started")

    def on_open_project(self, event):
        """Handle open project menu item"""
        with wx.DirDialog(self, "Choose project directory") as dialog:
            if dialog.ShowModal() == wx.ID_OK:
                project_dir = dialog.GetPath()
                self.output_dir.SetValue(project_dir)
                self.publish_dir.SetValue(project_dir)
                self.req_project_dir.SetValue(project_dir)
                self.SetStatusText(f"Opened project: {project_dir}")

    def on_exit(self, event):
        """Handle exit menu item"""
        self.Close()

    def on_about(self, event):
        """Handle about menu item"""
        info = wx.adv.AboutDialogInfo()
        info.SetName("PyPI Package Maker")
        info.SetVersion("1.0.0")
        info.SetDescription(
            "A GUI tool for creating and publishing Python packages to PyPI")
        info.SetDevelopers(["Your Name"])
        wx.adv.AboutBox(info)

    def on_browse_output_dir(self, event):
        """Browse for output directory"""
        with wx.DirDialog(self, "Choose output directory") as dialog:
            if dialog.ShowModal() == wx.ID_OK:
                self.output_dir.SetValue(dialog.GetPath())

    def on_browse_publish_dir(self, event):
        """Browse for package directory to publish"""
        with wx.DirDialog(self, "Choose package directory") as dialog:
            if dialog.ShowModal() == wx.ID_OK:
                self.publish_dir.SetValue(dialog.GetPath())

    def on_browse_req_dir(self, event):
        """Browse for project directory for requirements"""
        with wx.DirDialog(self, "Choose project directory") as dialog:
            if dialog.ShowModal() == wx.ID_OK:
                self.req_project_dir.SetValue(dialog.GetPath())

    def on_browse_main_script(self, event):
        """Browse for main script file"""
        with wx.FileDialog(self,
                           "Choose main script",
                           wildcard="Python files (*.py)|*.py") as dialog:
            if dialog.ShowModal() == wx.ID_OK:
                self.main_script.SetValue(dialog.GetPath())

    def on_browse_exe_output(self, event):
        """Browse for executable output directory"""
        with wx.DirDialog(self, "Choose output directory") as dialog:
            if dialog.ShowModal() == wx.ID_OK:
                self.exe_output_dir.SetValue(dialog.GetPath())

    def on_browse_icon(self, event):
        """Browse for icon file"""
        with wx.FileDialog(
                self,
                "Choose icon file",
                wildcard="Icon files (*.ico)|*.ico|PNG files (*.png)|*.png"
        ) as dialog:
            if dialog.ShowModal() == wx.ID_OK:
                self.icon_file.SetValue(dialog.GetPath())

    def on_create_package(self, event):
        """Handle create package button"""
        self.run_in_thread(self._create_package)

    def on_build_distribution(self, event):
        """Handle build distribution button"""
        self.run_in_thread(self._build_distribution)

    def on_upload_to_pypi(self, event):
        """Handle upload to PyPI button"""
        self.run_in_thread(self._upload_to_pypi)

    def on_build_and_upload(self, event):
        """Handle build and upload button"""
        self.run_in_thread(self._build_and_upload)

    def on_scan_dependencies(self, event):
        """Handle scan dependencies button"""
        self.run_in_thread(self._scan_dependencies)

    def on_generate_requirements(self, event):
        """Handle generate requirements button"""
        self.run_in_thread(self._generate_requirements)

    def on_build_executable(self, event):
        """Handle build executable button"""
        self.run_in_thread(self._build_executable)

    def run_in_thread(self, target_function):
        """Run a function in a separate thread to avoid blocking the UI"""
        thread = threading.Thread(target=target_function)
        thread.daemon = True
        thread.start()

    def _create_package(self):
        """Create package structure in background thread"""
        try:
            wx.CallAfter(self.package_log.Clear)
            wx.CallAfter(self.SetStatusText, "Creating package...")

            package_info = {
                'name': self.package_name.GetValue(),
                'version': self.package_version.GetValue(),
                'author': self.package_author.GetValue(),
                'email': self.package_email.GetValue(),
                'description': self.package_description.GetValue(),
                'url': self.package_url.GetValue(),
                'license': self.package_license.GetValue(),
                'output_dir': self.output_dir.GetValue()
            }

            def log_callback(message):
                wx.CallAfter(self.package_log.AppendText, message + "\n")

            success = self.package_builder.create_package(
                package_info, log_callback)

            if success:
                wx.CallAfter(self.SetStatusText,
                             "Package created successfully!")
            else:
                wx.CallAfter(self.SetStatusText, "Package creation failed!")

        except Exception as e:
            wx.CallAfter(self.package_log.AppendText, f"Error: {str(e)}\n")
            wx.CallAfter(self.SetStatusText,
                         "Error occurred during package creation")

    def _build_distribution(self):
        """Build distribution in background thread"""
        try:
            wx.CallAfter(self.publish_log.Clear)
            wx.CallAfter(self.SetStatusText, "Building distribution...")

            package_dir = self.publish_dir.GetValue()

            def log_callback(message):
                wx.CallAfter(self.publish_log.AppendText, message + "\n")

            success = self.pypi_publisher.build_distribution(
                package_dir, log_callback)

            if success:
                wx.CallAfter(self.SetStatusText,
                             "Distribution built successfully!")
            else:
                wx.CallAfter(self.SetStatusText, "Distribution build failed!")

        except Exception as e:
            wx.CallAfter(self.publish_log.AppendText, f"Error: {str(e)}\n")
            wx.CallAfter(self.SetStatusText,
                         "Error occurred during distribution build")

    def _upload_to_pypi(self):
        """Upload to PyPI in background thread"""
        try:
            wx.CallAfter(self.SetStatusText, "Uploading to PyPI...")

            package_dir = self.publish_dir.GetValue()
            repository = "testpypi" if "test" in self.repository.GetValue(
            ).lower() else "pypi"
            username = self.pypi_username.GetValue()
            password = self.pypi_password.GetValue()

            def log_callback(message):
                wx.CallAfter(self.publish_log.AppendText, message + "\n")

            success = self.pypi_publisher.upload_to_pypi(
                package_dir, repository, username, password, log_callback)

            if success:
                wx.CallAfter(self.SetStatusText,
                             "Upload completed successfully!")
            else:
                wx.CallAfter(self.SetStatusText, "Upload failed!")

        except Exception as e:
            wx.CallAfter(self.publish_log.AppendText, f"Error: {str(e)}\n")
            wx.CallAfter(self.SetStatusText, "Error occurred during upload")

    def _build_and_upload(self):
        """Build and upload in background thread"""
        self._build_distribution()
        if "successfully" in self.GetStatusText():
            self._upload_to_pypi()

    def _scan_dependencies(self):
        """Scan dependencies in background thread"""
        try:
            wx.CallAfter(self.dependencies_list.DeleteAllItems)
            wx.CallAfter(self.SetStatusText, "Scanning dependencies...")

            project_dir = self.req_project_dir.GetValue()
            dependencies = self.requirements_generator.scan_dependencies(
                project_dir)

            for i, (package, version) in enumerate(dependencies.items()):
                wx.CallAfter(self.dependencies_list.InsertItem, i, package)
                wx.CallAfter(self.dependencies_list.SetItem, i, 1, version)
                wx.CallAfter(self.dependencies_list.SetItem, i, 2, "Yes")

            wx.CallAfter(self.SetStatusText,
                         f"Found {len(dependencies)} dependencies")

        except Exception as e:
            wx.CallAfter(self.SetStatusText,
                         f"Error scanning dependencies: {str(e)}")

    def _generate_requirements(self):
        """Generate requirements.txt in background thread"""
        try:
            wx.CallAfter(self.SetStatusText, "Generating requirements.txt...")

            project_dir = self.req_project_dir.GetValue()
            freeze_versions = self.freeze_versions.GetValue()
            include_dev = self.include_dev_deps.GetValue()

            success = self.requirements_generator.generate_requirements(
                project_dir, freeze_versions, include_dev)

            if success:
                wx.CallAfter(self.SetStatusText,
                             "requirements.txt generated successfully!")
            else:
                wx.CallAfter(self.SetStatusText,
                             "Failed to generate requirements.txt!")

        except Exception as e:
            wx.CallAfter(self.SetStatusText,
                         f"Error generating requirements: {str(e)}")

    def _build_executable(self):
        """Build executable in background thread"""
        try:
            wx.CallAfter(self.exe_log.Clear)
            wx.CallAfter(self.SetStatusText, "Building executable...")

            options = {
                'script':
                self.main_script.GetValue(),
                'output_dir':
                self.exe_output_dir.GetValue(),
                'one_file':
                self.one_file.GetValue(),
                'no_console':
                self.no_console.GetValue(),
                'icon':
                self.icon_file.GetValue() if self.add_icon.GetValue() else None
            }

            def log_callback(message):
                wx.CallAfter(self.exe_log.AppendText, message + "\n")

            success = self.executable_builder.build_executable(
                options, log_callback)

            if success:
                wx.CallAfter(self.SetStatusText,
                             "Executable built successfully!")
            else:
                wx.CallAfter(self.SetStatusText, "Executable build failed!")

        except Exception as e:
            wx.CallAfter(self.exe_log.AppendText, f"Error: {str(e)}\n")
            wx.CallAfter(self.SetStatusText,
                         "Error occurred during executable build")


class PyPIPackageMakerApp(wx.App):

    def OnInit(self):
        frame = MainFrame()
        frame.Show()
        return True


def main():
    """Main function for standalone script usage"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='PyPI Package Maker - GUI tool for creating and publishing Python packages',
        prog='main'
    )
    
    parser.add_argument('--check-deps', action='store_true',
                       help='Check if GUI dependencies (wxPython) are available')
    parser.add_argument('--install-deps', action='store_true', 
                       help='Install GUI dependencies if missing')
    parser.add_argument('--version', action='version',
                       version='PyPI Package Maker 1.0.0')
    
    args = parser.parse_args()
    
    if args.check_deps:
        print("🔍 Checking GUI dependencies...")
        try:
            import wx
            print("✅ wxPython is available")
            print(f"   Version: {wx.version()}")
            return 0
        except ImportError:
            print("❌ wxPython is not available")
            print("   Install with: pip install wxPython")
            return 1
    
    if args.install_deps:
        print("📦 Installing GUI dependencies...")
        try:
            import subprocess
            subprocess.check_call([sys.executable, "-m", "pip", "install", "wxPython"])
            print("✅ wxPython installed successfully")
            return 0
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install wxPython: {e}")
            return 1
    
    # Default: Launch GUI application
    try:
        import wx
        print("🚀 Launching PyPI Package Maker GUI...")
        app = PyPIPackageMakerApp()
        app.MainLoop()
        return 0
    except ImportError:
        print("❌ wxPython is not available")
        print("   Install with: pip install wxPython")
        print("   Or run: python main.py --install-deps")
        return 1
    except Exception as e:
        print(f"❌ Error launching GUI: {e}")
        return 1


if __name__ == '__main__':
    import sys
    sys.exit(main())
