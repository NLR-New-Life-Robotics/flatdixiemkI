"""Flatline Dixie Mark I - Custom PyQt5 control console (GUI v1.1)."""

import sys
import os
import json
import html
import pprint
import shutil
import datetime
from pathlib import Path
from functools import partial
from typing import Any, Callable, Dict, List, Optional, Tuple

GUI_VERSION = "1.1"

from PyQt5.QtCore import Qt, QThread, pyqtSignal, QSize
from PyQt5.QtWidgets import (
    QApplication,
    QFileDialog,
    QInputDialog,
    QMessageBox,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QTextEdit,
    QLabel,
    QTabWidget,
    QPlainTextEdit,
    QComboBox,
    QGridLayout,
    QGroupBox,
    QSizePolicy,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QStackedWidget,
)


def _ensure_package_path() -> None:
    package_root = Path(__file__).resolve().parent
    repo_root = package_root.parent
    candidate = str(repo_root)
    if candidate not in sys.path:
        sys.path.insert(0, candidate)


_ensure_package_path()

from flatline_dixie import chat
from flatline_dixie.checks import (
    ssh_hardening_check,
    smb_hardening_check,
    system_hardening_check,
    anti_spying_check,
    inetd_check,
    firewall_security,
    firewall_installation,
    block_remote_apps as block_remote_module,
    loopback_restriction,
    account_security,
    rootkit_remediation,
    integrated_security,
)
from flatline_dixie.checks.security_hardening import (
    run_full_hardening,
    run_integrated_security_suite,
    run_integrated_hardening_suite,
    harden_ssh,
    disable_rdp_vnc,
    secure_smb,
    disable_cameras,
    disable_servers,
    disable_inetd_services,
    block_remote_apps as block_remote_apps_task,
    disable_spying_services as disable_spying_services_task,
    block_loopback as block_loopback_task,
    cleanup_accounts as cleanup_accounts_task,
    remove_passwordless_sudo,
    install_security_tools,
    install_firewall_packages,
    harden_firewall,
    scan_rootkits,
    remediate_rootkit_findings,
    verify_boot_partitions,
)


class TaskRunner(QThread):
    completed = pyqtSignal(str, object)
    failed = pyqtSignal(str, str)

    def __init__(self, task_id: str, func: Callable, *, args: Optional[List[Any]] = None, kwargs: Optional[Dict[str, Any]] = None) -> None:
        super().__init__()
        self.task_id = task_id
        self.func = func
        self.args = args or []
        self.kwargs = kwargs or {}

    def run(self) -> None:  # pragma: no cover - GUI thread execution
        try:
            result = self.func(*self.args, **self.kwargs)
            self.completed.emit(self.task_id, result)
        except Exception as exc:  # pragma: no cover - defensive guard
            self.failed.emit(self.task_id, str(exc))


class FlatlineDixieMainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(f"Flatline Dixie Mark I v{GUI_VERSION} - Security Console")
        self.resize(1100, 760)

        self.task_titles: Dict[str, str] = {}
        self.buttons: List[QPushButton] = []
        self.current_thread: Optional[TaskRunner] = None
        self.current_task_id: Optional[str] = None
        self.current_task_title: Optional[str] = None
        self.vpn_store_path = os.path.join(os.path.expanduser("~"), ".flatline_dixie_vpn_profiles.json")
        self.vpn_profiles: Dict[str, str] = {}

        self.total_tasks_run = 0
        self.successful_tasks = 0
        self.failed_tasks = 0
        self.last_task_title = "None"
        self.last_status_message = "Ready."
        self.original_status_text = "Status: Idle"

        self._build_ui()
        self._update_runtime_summary()
        self.append_log(f"Flatline Dixie console ready (GUI v{GUI_VERSION}).")
        self._load_vpn_profiles()

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout()
        central.setLayout(layout)

        header_layout = QHBoxLayout()
        title = QLabel(f"<h1 style='margin:0;'>Flatline Dixie Mark I v{GUI_VERSION}</h1>")
        subtitle = QLabel("Adaptive security hardening workstation")
        subtitle.setStyleSheet("color: #8fa1c7;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)
        header_layout.addStretch()
        layout.addLayout(header_layout)

        self.status_label = QLabel()
        self.status_label.setWordWrap(True)
        layout.addWidget(self.status_label)

        self.tabs = QTabWidget()
        layout.addWidget(self.tabs, 2)

        self.tabs.addTab(self._build_overview_tab(), "Overview")
        self.tabs.addTab(self._build_actions_tab(), "Hardening Actions")
        self.tabs.addTab(self._build_summaries_tab(), "Summaries")
        self.tabs.addTab(self._build_console_tab(), "Assistant Console")

        layout.addWidget(QLabel("Event Log"))
        self.log_view = QTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setStyleSheet("background-color: #111; color: #ddd; font-family: monospace;")
        layout.addWidget(self.log_view, 3)

    def _build_overview_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)

        greeting_html = (
            "<p><b>Hello!</b> Welcome to the Flatline Dixie hardening console."
            " Review the overview below or jump into a module when you're ready.</p>"
        )

        intro = QLabel(greeting_html)
        intro.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
        intro.setTextFormat(Qt.TextFormat.RichText)
        intro.setWordWrap(True)
        layout.addWidget(intro)

        buttons_row = QHBoxLayout()
        full_task = partial(run_full_hardening, dry_run=False)
        self.secure_button = QPushButton("Run Full Secure System")
        self.secure_button.setMinimumHeight(48)
        self.secure_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.secure_button.clicked.connect(partial(self._start_task, "run_full", "Full System Hardening", full_task))
        self.task_titles["run_full"] = "Full System Hardening"
        self._register_button(self.secure_button)
        buttons_row.addWidget(self.secure_button, 2)

        # Add integrated security suite buttons
        integrated_audit_task = partial(run_integrated_security_suite, dry_run=False)
        self.integrated_audit_button = QPushButton("Integrated Security Audit")
        self.integrated_audit_button.setMinimumHeight(48)
        self.integrated_audit_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.integrated_audit_button.clicked.connect(partial(self._start_task, "integrated_audit", "Integrated Security Audit", integrated_audit_task))
        self.task_titles["integrated_audit"] = "Integrated Security Audit"
        self._register_button(self.integrated_audit_button)
        buttons_row.addWidget(self.integrated_audit_button, 2)

        integrated_hardening_task = partial(run_integrated_hardening_suite, dry_run=False, include_vpn=False)
        self.integrated_hardening_button = QPushButton("Integrated Hardening Suite")
        self.integrated_hardening_button.setMinimumHeight(48)
        self.integrated_hardening_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.integrated_hardening_button.clicked.connect(partial(self._start_task, "integrated_hardening", "Integrated Hardening Suite", integrated_hardening_task))
        self.task_titles["integrated_hardening"] = "Integrated Hardening Suite"
        self._register_button(self.integrated_hardening_button)
        buttons_row.addWidget(self.integrated_hardening_button, 2)

        self.preview_remote_button = QPushButton("Preview Remote App Block")
        self.preview_remote_button.clicked.connect(self._show_remote_preview)
        buttons_row.addWidget(self.preview_remote_button, 1)
        buttons_row.addStretch()
        layout.addLayout(buttons_row)

        self.overview_summary = QPlainTextEdit()
        self.overview_summary.setReadOnly(True)
        self.overview_summary.setPlaceholderText("Press Refresh Overview to gather current security insights.")
        layout.addWidget(self.overview_summary, 1)

        refresh_row = QHBoxLayout()
        self.refresh_overview_btn = QPushButton("Refresh Overview")
        self.refresh_overview_btn.clicked.connect(self._update_overview_summary)
        refresh_row.addWidget(self.refresh_overview_btn)
        refresh_row.addStretch()
        layout.addLayout(refresh_row)

        layout.addStretch()
        return widget

    def _build_actions_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)

        intro = QLabel("Select a module to view focused controls and launch hardening actions without clutter.")
        intro.setWordWrap(True)
        layout.addWidget(intro)

        content_layout = QHBoxLayout()
        layout.addLayout(content_layout, 1)

        self.module_list = QListWidget()
        self.module_list.setAlternatingRowColors(True)
        self.module_list.setSelectionMode(QListWidget.SingleSelection)
        self.module_list.setFixedWidth(220)
        content_layout.addWidget(self.module_list)

        self.module_stack = QStackedWidget()
        content_layout.addWidget(self.module_stack, 1)

        modules: List[Tuple[str, str, List[Tuple[str, str, str, Callable[[], Any]]], Optional[Callable[[], QWidget]]]] = [
            (
                "Integrated Security Suite",
                "High-performance integrated security operations with parallel processing and optimized workflows.",
                [
                    ("integrated_audit", "Run Integrated Audit", "Comprehensive security audit with parallel processing.", partial(run_integrated_security_suite, dry_run=False)),
                    ("integrated_hardening", "Run Integrated Hardening", "Full security hardening with performance optimization.", partial(run_integrated_hardening_suite, dry_run=False)),
                    ("integrated_hardening_vpn", "Integrated Hardening + VPN", "Full hardening including VPN setup.", partial(run_integrated_hardening_suite, dry_run=False, include_vpn=True)),
                ],
                None,
            ),
            (
                "SSH Hardening",
                "Lock down OpenSSH with restrictive defaults and safer authentication policies.",
                [("harden_ssh", "Harden SSH", "Apply opinionated OpenSSH lockdown.", partial(harden_ssh, dry_run=False))],
                None,
            ),
            (
                "SMB Hardening",
                "Reconfigure Samba to eliminate insecure shares and unwanted exposure.",
                [("secure_smb", "Harden SMB", "Apply Samba security baseline.", partial(secure_smb, dry_run=False))],
                None,
            ),
            (
                "Core Services",
                "Run the core service hardening checklist to tighten baseline configurations.",
                [
                    (
                        "harden_system",
                        "Harden Core Services",
                        "Run system hardening checklist.",
                        partial(system_hardening_check.apply_full_hardening, dry_run=False),
                    )
                ],
                None,
            ),
            (
                "Remote Desktop",
                "Stop RDP/VNC style services and ensure related ports stay closed.",
                [("disable_rdp", "Disable RDP/VNC", "Stop remote desktop services and deny ports.", partial(disable_rdp_vnc, dry_run=False))],
                None,
            ),
            (
                "Camera Controls",
                "Disconnect local camera hardware and block streaming endpoints.",
                [("disable_cameras", "Disable Cameras", "Disconnect local camera devices.", partial(disable_cameras, dry_run=False))],
                None,
            ),
            (
                "Legacy Servers",
                "Mask or disable unused legacy server daemons to shrink the attack surface.",
                [("disable_servers", "Disable Legacy Servers", "Stop unused network daemons.", partial(disable_servers, dry_run=False))],
                None,
            ),
            (
                "Spying Services",
                "Cut off background services commonly abused for surveillance or data leakage.",
                [("disable_spying", "Disable Spying Services", "Shut down communication services.", partial(disable_spying_services_task, dry_run=False))],
                None,
            ),
            (
                "inetd/xinetd",
                "Disable legacy super-server daemons that should never run on hardened systems.",
                [("harden_inetd", "Harden inetd/xinetd", "Mask legacy super-server daemons.", partial(disable_inetd_services, dry_run=False))],
                None,
            ),
            (
                "Remote Applications",
                "Block remote-access ports and enforce application restrictions.",
                [("harden_remote_apps", "Block Remote Apps", "Reject ports used by remote access tools.", partial(block_remote_apps_task, dry_run=False))],
                None,
            ),
            (
                "Loopback Protection",
                "Prevent localhost abuse by dropping unauthorized loopback traffic.",
                [("harden_loopback", "Block Loopback Traffic", "Drop 127.0.0.0/24 and lo interface flows.", partial(block_loopback_task, dry_run=False))],
                None,
            ),
            (
                "Account Security",
                "Audit and remediate local accounts, groups, and suspicious symlinks.",
                [
                    (
                        "cleanup_accounts",
                        "Cleanup Accounts",
                        "Remove unneeded users/groups and break symlinks.",
                        partial(cleanup_accounts_task, auto_remove=True, break_symlinks=True, dry_run=False),
                    )
                ],
                None,
            ),
            (
                "Rootkit Response",
                "Automatically remediate rootkit scanner alerts and repair known issues.",
                [("remediate_rootkits", "Remediate Rootkit Alerts", "Clean scanner warnings and lock service accounts.", partial(remediate_rootkit_findings, dry_run=False))],
                None,
            ),
            (
                "Firewall",
                "Tighten firewall policies and export current rules for auditing.",
                [("harden_firewall", "Harden Firewall", "Export and tighten firewall policies.", partial(harden_firewall, dry_run=False))],
                None,
            ),
            (
                "Privilege Hygiene",
                "Remove passwordless sudo entries to keep privilege escalation gated.",
                [("remove_nopasswd", "Remove Passwordless sudo", "Require credentials for privileged escalation.", partial(remove_passwordless_sudo, dry_run=False))],
                None,
            ),
            (
                "Security Tooling",
                "Ensure core security utilities are installed and ready for use.",
                [("install_security_tools", "Install Security Tooling", "Install rkhunter, chkrootkit, fail2ban.", partial(install_security_tools, dry_run=False))],
                None,
            ),
            (
                "Diagnostics",
                "Run investigative utilities to capture current system health snapshots.",
                [
                    ("scan_rootkits", "Run Rootkit Scan", "Execute chkrootkit and rkhunter sweeps.", partial(scan_rootkits, dry_run=False)),
                    ("verify_boot", "Verify Boot Partitions", "Inspect MMC boot partitions for tampering.", partial(verify_boot_partitions, dry_run=False)),
                    (
                        "firewall_export",
                        "Export Firewall State",
                        "Produce a firewall ruleset export and summary.",
                        partial(firewall_security.export_firewall_security, dry_run=False),
                    ),
                ],
                None,
            ),
            (
                "VPN Profiles",
                "Manage OpenVPN profiles used by this workstation.",
                [],
                self._build_vpn_group,
            ),
        ]

        for title, description, actions, extra_builder in modules:
            extra_widget = extra_builder() if extra_builder else None
            self._add_module_screen(title, description, actions, extra_widget)

        self.module_list.currentRowChanged.connect(self.module_stack.setCurrentIndex)
        if self.module_list.count():
            self.module_list.setCurrentRow(0)

        layout.addStretch()
        return widget

    def _build_vpn_group(self) -> QGroupBox:
        group = QGroupBox("VPN Profile Management")
        layout = QGridLayout()
        group.setLayout(layout)

        self.vpn_profile_combo = QComboBox()
        self.vpn_profile_combo.setEditable(False)
        self.vpn_profile_combo.setToolTip("Available VPN profiles loaded from the workspace")
        self.vpn_profile_combo.currentTextChanged.connect(self._vpn_selection_changed)
        layout.addWidget(QLabel("Profiles"), 0, 0)
        layout.addWidget(self.vpn_profile_combo, 0, 1, 1, 3)

        btn_add = QPushButton("Add Profile")
        btn_add.clicked.connect(self._vpn_add)
        self._register_button(btn_add)
        layout.addWidget(btn_add, 1, 0)

        btn_remove = QPushButton("Remove Profile")
        btn_remove.clicked.connect(self._vpn_remove)
        self._register_button(btn_remove)
        layout.addWidget(btn_remove, 1, 1)

        btn_clone = QPushButton("Clone")
        btn_clone.clicked.connect(self._vpn_clone)
        self._register_button(btn_clone)
        layout.addWidget(btn_clone, 1, 2)

        btn_configure = QPushButton("Configure")
        btn_configure.clicked.connect(self._vpn_configure)
        self._register_button(btn_configure)
        layout.addWidget(btn_configure, 1, 3)

        btn_export = QPushButton("Export")
        btn_export.clicked.connect(self._vpn_export)
        self._register_button(btn_export)
        layout.addWidget(btn_export, 2, 0)

        profile_path_layout = QHBoxLayout()
        profile_path_layout.addWidget(QLabel("Profile Path:"))
        self.vpn_profile_path = QLineEdit()
        self.vpn_profile_path.setPlaceholderText("/etc/openvpn/client/profile.ovpn")
        profile_path_layout.addWidget(self.vpn_profile_path, 1)
        layout.addLayout(profile_path_layout, 2, 1, 1, 3)

        btn_import = QPushButton("Import from Path")
        btn_import.clicked.connect(self._vpn_import)
        self._register_button(btn_import)
        layout.addWidget(btn_import, 3, 0)

        layout.setColumnStretch(1, 1)
        layout.setColumnStretch(2, 1)

        return group

    def _add_module_screen(
        self,
        title: str,
        description: str,
        actions: List[Tuple[str, str, str, Callable[[], Any]]],
        extra_widget: Optional[QWidget] = None,
    ) -> None:
        item = QListWidgetItem(title)
        size = item.sizeHint()
        size.setHeight(max(size.height(), 32))
        item.setSizeHint(size)
        self.module_list.addItem(item)
        screen = self._create_module_screen(description, actions, extra_widget)
        self.module_stack.addWidget(screen)

    def _create_module_screen(
        self,
        description: str,
        actions: List[Tuple[str, str, str, Callable[[], Any]]],
        extra_widget: Optional[QWidget] = None,
    ) -> QWidget:
        container = QWidget()
        layout = QVBoxLayout()
        container.setLayout(layout)

        if description:
            desc_label = QLabel(description)
            desc_label.setWordWrap(True)
            layout.addWidget(desc_label)

        for task_id, label_text, tooltip, func in actions:
            button = QPushButton(label_text)
            button.setToolTip(tooltip)
            button.setMinimumHeight(44)
            button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            button.clicked.connect(partial(self._start_task, task_id, label_text, func))
            self.task_titles[task_id] = label_text
            self._register_button(button)
            layout.addWidget(button)

        if extra_widget is not None:
            layout.addWidget(extra_widget)

        layout.addStretch()
        return container

    def _build_summaries_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)

        self.summary_combo = QComboBox()
        self.summary_sources = [
            ("Integrated Security", integrated_security.get_integrated_security_summary),
            ("SSH Hardening", ssh_hardening_check.get_ssh_hardening_summary),
            ("SMB Hardening", smb_hardening_check.get_smb_security_summary),
            ("System Hardening", system_hardening_check.get_system_hardening_summary),
            ("Anti-Spying", anti_spying_check.get_anti_spying_summary),
            ("inetd/xinetd", inetd_check.get_inetd_summary),
            ("Remote Applications", block_remote_module.get_remote_app_summary),
            ("Loopback Restriction", loopback_restriction.get_loopback_summary),
            ("Account Security", account_security.get_account_security_summary),
            ("Rootkit Remediation", rootkit_remediation.get_rootkit_remediation_summary),
            ("Firewall", firewall_security.get_firewall_summary),
            ("Firewall Tooling", firewall_installation.get_firewall_installation_summary),
        ]
        for label, func in self.summary_sources:
            self.summary_combo.addItem(label, func)
        layout.addWidget(self.summary_combo)

        refresh_row = QHBoxLayout()
        self.summary_refresh_btn = QPushButton("Load Summary")
        self.summary_refresh_btn.clicked.connect(self._refresh_summary)
        refresh_row.addWidget(self.summary_refresh_btn)
        refresh_row.addStretch()
        layout.addLayout(refresh_row)

        self.summary_output = QPlainTextEdit()
        self.summary_output.setReadOnly(True)
        self.summary_output.setStyleSheet("font-family: monospace;")
        self.summary_output.setPlaceholderText("Load a summary to review the latest scan results.")
        layout.addWidget(self.summary_output, 1)

        layout.addStretch()
        return widget

    def _build_console_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout()
        widget.setLayout(layout)

        self.console_output = QTextEdit()
        self.console_output.setReadOnly(True)
        self.console_output.setStyleSheet("background-color: #0c0c0c; color: #e0e0e0; font-family: monospace;")
        layout.addWidget(self.console_output, 1)

        console_row = QHBoxLayout()
        self.console_input = QLineEdit()
        self.console_input.setPlaceholderText("Type a command (e.g., harden_ssh, firewall_summary, help)...")
        self.console_input.returnPressed.connect(self._handle_console_command)
        console_row.addWidget(self.console_input)

        self.console_send_btn = QPushButton("Send Command")
        self.console_send_btn.clicked.connect(self._handle_console_command)
        console_row.addWidget(self.console_send_btn)
        layout.addLayout(console_row)

        return widget

    def _register_button(self, button: QPushButton) -> None:
        self.buttons.append(button)

    def append_log(self, text: str, level: str = "info") -> None:
        colors = {
            "info": "#cfd8dc",
            "task": "#82aaff",
            "success": "#4caf50",
            "error": "#ff5370",
        }
        safe = html.escape(text).replace("\n", "<br>")
        color = colors.get(level, colors["info"])
        self.log_view.append(f"<span style='color:{color};'>{safe}</span>")
        scrollbar = self.log_view.verticalScrollBar()
        if scrollbar:
            scrollbar.setValue(scrollbar.maximum())

    def _set_busy(self, busy: bool) -> None:
        for button in self.buttons:
            button.setEnabled(not busy)
        self.console_input.setEnabled(not busy)
        self.console_send_btn.setEnabled(not busy)
        if hasattr(self, "vpn_profile_combo"):
            self.vpn_profile_combo.setEnabled(not busy)

    def _update_runtime_summary(
        self,
        *,
        running: bool = False,
        running_title: Optional[str] = None,
        last_message: Optional[str] = None,
    ) -> None:
        if last_message is not None:
            self.last_status_message = last_message

        if self.total_tasks_run:
            summary = (
                "Runtime Summary: "
                f"{self.successful_tasks} success, {self.failed_tasks} failed "
                f"({self.total_tasks_run} total). Last task: {self.last_task_title}."
            )
            if not running and self.last_status_message:
                summary += f" Last result: {self.last_status_message}"
        else:
            summary = "Runtime Summary: Ready. No tasks run yet."

        if running and running_title:
            summary += f" Running: {running_title}..."

        self.status_label.setText(summary)

    def _record_task_outcome(self, title: str, success: bool, message: str) -> None:
        self.total_tasks_run += 1
        if success:
            self.successful_tasks += 1
        else:
            self.failed_tasks += 1

        self.last_task_title = title
        fallback = "Task completed successfully." if success else "Task encountered issues."
        final_message = message or fallback
        self.current_task_title = None
        self._update_runtime_summary(last_message=final_message)

        archived_path = self._auto_archive_session_log()
        if archived_path is not None:
            self.append_log(f"Session log archived to {archived_path}", "task")

    def _start_task(self, task_id: str, title: str, func: Callable) -> None:
        if self.current_thread is not None:
            running = self.task_titles.get(self.current_task_id or "", "Current task")
            self.append_log(f"Cannot start '{title}'. '{running}' is still running.", "error")
            return

        self.current_task_title = title
        self._update_runtime_summary(running=True, running_title=title)
        self.append_log(f"Starting {title}...", "task")

        self._set_busy(True)
        self.current_task_id = task_id
        runner = TaskRunner(task_id, func)
        self.current_thread = runner
        runner.completed.connect(self._task_completed)
        runner.failed.connect(self._task_failed)
        runner.finished.connect(self._task_finished)
        runner.start()

    def _task_completed(self, task_id: str, result: Any) -> None:
        title = self.task_titles.get(task_id, task_id)
        info = self._normalize_result(result)
        success_flag = info["success"]
        success = True if success_flag is None else bool(success_flag)
        status = "SUCCESS" if success else "FAILED"
        level = "success" if success else "error"
        message = info["message"] or "Task finished."
        self.append_log(f"{title}: {status} - {message}", level)

        if info.get("report"):
            self.append_log(info["report"], "task")

        details = info.get("details")
        if details:
            rendered = pprint.pformat(details, compact=False)
            self.append_log(rendered, "task")

        self._record_task_outcome(title, success, message)

    def _task_failed(self, task_id: str, message: str) -> None:
        title = self.task_titles.get(task_id, task_id)
        failure_message = message or "Task encountered an unexpected error."
        self.append_log(f"{title}: ERROR - {failure_message}", "error")
        self._record_task_outcome(title, False, failure_message)

    def _task_finished(self) -> None:
        self._set_busy(False)
        if self.current_thread is not None:
            self.current_thread.deleteLater()
        self.current_thread = None
        self.current_task_id = None
        self._update_runtime_summary()

    def _normalize_result(self, result: Any) -> Dict[str, Any]:
        info: Dict[str, Any] = {
            "success": None,
            "message": "",
            "details": None,
            "report": None,
        }

        if isinstance(result, dict):
            info["success"] = result.get("success")
            info["message"] = str(result.get("message", ""))
            if "details" in result:
                info["details"] = result["details"]
            elif "results" in result:
                info["details"] = result["results"]
            if "report" in result:
                info["report"] = result["report"]
        elif isinstance(result, (list, tuple)):
            if result:
                info["success"] = bool(result[0])
            if len(result) > 1:
                info["message"] = str(result[1])
            if len(result) > 2:
                info["details"] = list(result[2:])
        elif isinstance(result, str):
            info["message"] = result
        else:
            info["message"] = repr(result)

        return info

    def _save_log_dialog(self) -> bool:
        default_path = Path.home() / "flatline_dixie_session.log"
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Session Log",
            str(default_path),
            "Text Files (*.txt);;All Files (*)",
        )
        if not file_path:
            return False
        try:
            with open(file_path, "w", encoding="utf-8") as handle:
                handle.write(self.log_view.toPlainText())
        except Exception as exc:  # pragma: no cover - GUI prompt
            QMessageBox.critical(self, "Save Error", f"Could not save the session log:\n{exc}")
            return False

        self.append_log(f"Session log saved to {file_path}", "success")
        return True

    def _auto_archive_session_log(self) -> Optional[Path]:
        logs_dir = Path.home() / "flatline_dixie_logs"
        try:
            logs_dir.mkdir(parents=True, exist_ok=True)
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            file_path = logs_dir / f"session_{timestamp}.log"
            with open(file_path, "w", encoding="utf-8") as handle:
                handle.write(self.log_view.toPlainText())
        except Exception as exc:  # pragma: no cover - best effort archive
            self.append_log(f"Unable to archive session log automatically: {exc}", "error")
            return None

        return file_path

    def closeEvent(self, a0) -> None:  # pragma: no cover - GUI lifecycle
        prompt = QMessageBox(self)
        prompt.setWindowTitle("Save Session?")
        prompt.setIcon(QMessageBox.Question)
        prompt.setText("Would you like to save the session log before exiting?")
        prompt.setStandardButtons(QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel)
        response = prompt.exec()
        
        if response == QMessageBox.Yes:
            try:
                saved_path = self._save_session_log()
                if saved_path:
                    QMessageBox.information(self, "Session Saved", f"Session log saved to:\n{saved_path}")
                    a0.accept()
                else:
                    a0.ignore()
            except Exception as exc:
                QMessageBox.warning(self, "Save Failed", f"Failed to save session: {exc}")
                a0.ignore()
        elif response == QMessageBox.No:
            a0.accept()
        else:
            a0.ignore()

    def _update_overview_summary(self) -> None:
        snapshots: List[str] = []

        def add_snapshot(label: str, producer: Callable) -> None:
            try:
                outcome = producer()
                if isinstance(outcome, tuple) and len(outcome) >= 2:
                    ok, message = outcome[0], outcome[1]
                    status = "OK" if ok else "ISSUES"
                    snapshots.append(f"{label}: {status}")
                    snapshots.append(message.splitlines()[0])
                elif isinstance(outcome, str):
                    snapshots.append(f"{label}: {outcome}")
                else:
                    snapshots.append(f"{label}: {outcome}")
            except Exception as exc:
                snapshots.append(f"{label}: error - {exc}")

        add_snapshot("SSH", ssh_hardening_check.verify_ssh_hardening)
        add_snapshot("SMB", smb_hardening_check.verify_smb_security)
        add_snapshot("System", system_hardening_check.verify_system_hardening)

        try:
            snapshots.append(block_remote_module.get_remote_app_summary())
        except Exception as exc:
            snapshots.append(f"Remote Applications: error - {exc}")

        try:
            snapshots.append(loopback_restriction.get_loopback_summary())
        except Exception as exc:
            snapshots.append(f"Loopback: error - {exc}")

        try:
            account_overview = account_security.get_account_security_summary().splitlines()[0]
            snapshots.append(account_overview)
        except Exception as exc:
            snapshots.append(f"Account Security: error - {exc}")

        try:
            rootkit_overview = rootkit_remediation.get_rootkit_remediation_summary().splitlines()[0]
            snapshots.append(rootkit_overview)
        except Exception as exc:
            snapshots.append(f"Rootkit Remediation: error - {exc}")

        try:
            snapshots.append(firewall_security.get_firewall_summary())
        except Exception as exc:
            snapshots.append(f"Firewall: error - {exc}")

        self.overview_summary.setPlainText("\n".join(snapshots))

    def _show_remote_preview(self) -> None:
        try:
            preview = block_remote_module.preview_remote_app_block()
            self.overview_summary.setPlainText(preview)
            self.append_log("Generated remote application block preview.")
        except Exception as exc:
            self.append_log(f"Unable to build preview: {exc}", "error")

    def _refresh_summary(self) -> None:
        if not hasattr(self, "summary_combo"):
            return
        func = self.summary_combo.currentData()
        if not callable(func):
            return
        try:
            text = func()
        except Exception as exc:
            text = f"Summary retrieval failed: {exc}"
        self.summary_output.setPlainText(str(text) if text is not None else "")
        self._load_vpn_profiles()

    def _handle_console_command(self) -> None:
        user_text = self.console_input.text().strip()
        if not user_text:
            return
        self.console_input.clear()
        self._append_console_line("[You]", user_text, "#82aaff")
        try:
            response = chat.handle_input(user_text)
        except Exception as exc:  # pragma: no cover - defensive guard
            response = f"Error: {exc}"
        self._append_console_line("[Dixie]", response, "#c3e88d")

    def _append_console_line(self, prefix: str, text: str, color: str) -> None:
        safe = html.escape(text).replace("\n", "<br>")
        self.console_output.append(f"<span style='color:{color};'>{prefix} {safe}</span>")
        scrollbar = self.console_output.verticalScrollBar()
        if scrollbar:
            scrollbar.setValue(scrollbar.maximum())

    # VPN management helpers -------------------------------------------------

    def _load_vpn_profiles(self) -> None:
        try:
            if os.path.exists(self.vpn_store_path):
                with open(self.vpn_store_path, "r", encoding="utf-8") as handle:
                    self.vpn_profiles = json.load(handle)
            else:
                self.vpn_profiles = {}
        except Exception as exc:
            self.append_log(f"Failed to load VPN profiles: {exc}", "error")
            self.vpn_profiles = {}

        if hasattr(self, "vpn_profile_combo"):
            current = self.vpn_profile_combo.currentText()
            self.vpn_profile_combo.blockSignals(True)
            self.vpn_profile_combo.clear()
            for name in sorted(self.vpn_profiles.keys()):
                self.vpn_profile_combo.addItem(name)
            selected_name = ""
            if current and current in self.vpn_profiles:
                selected_name = current
            elif self.vpn_profiles:
                selected_name = sorted(self.vpn_profiles.keys())[0]
            if selected_name:
                idx = self.vpn_profile_combo.findText(selected_name)
                if idx >= 0:
                    self.vpn_profile_combo.setCurrentIndex(idx)
            self.vpn_profile_combo.blockSignals(False)
            self._vpn_selection_changed(self.vpn_profile_combo.currentText())

    def _save_vpn_profiles(self) -> None:
        try:
            with open(self.vpn_store_path, "w", encoding="utf-8") as handle:
                json.dump(self.vpn_profiles, handle, indent=2, sort_keys=True)
        except Exception as exc:
            self.append_log(f"Failed to save VPN profiles: {exc}", "error")

    def _vpn_add(self) -> None:
        name, ok = self._prompt_text("Add VPN Profile", "Profile name:")
        if not ok or not name:
            return
        name = name.strip()
        if name in self.vpn_profiles:
            self._show_message("VPN profile already exists.", QMessageBox.Warning)
            return
        path = self.vpn_profile_path.text().strip()
        if not path:
            self._show_message("Provide a configuration path before adding a profile.", QMessageBox.Warning)
            return
        if not os.path.exists(path):
            self._show_message("Warning: specified configuration file does not exist.", QMessageBox.Warning)
        self.vpn_profiles[name] = path
        self._save_vpn_profiles()
        self._load_vpn_profiles()
        self.append_log(f"VPN profile '{name}' added.", "task")

    def _vpn_remove(self) -> None:
        name = self.vpn_profile_combo.currentText()
        if not name:
            self._show_message("No VPN profile selected to remove.", QMessageBox.Warning)
            return
        self.vpn_profiles.pop(name, None)
        self._save_vpn_profiles()
        self._load_vpn_profiles()
        self.append_log(f"VPN profile '{name}' removed.", "task")

    def _vpn_clone(self) -> None:
        source_name = self.vpn_profile_combo.currentText()
        if not source_name:
            self._show_message("Select a VPN profile to clone.", QMessageBox.Warning)
            return
        source_path = self.vpn_profiles.get(source_name)
        if not source_path:
            self._show_message("Selected VPN profile has no configuration path.", QMessageBox.Warning)
            return
        new_name, ok = self._prompt_text("Clone VPN Profile", "New profile name:", f"{source_name}_copy")
        if not ok or not new_name:
            return
        new_name = new_name.strip()
        if new_name in self.vpn_profiles:
            self._show_message("A VPN profile with this name already exists.", QMessageBox.Warning)
            return
        self.vpn_profiles[new_name] = source_path
        self._save_vpn_profiles()
        self._load_vpn_profiles()
        self.append_log(f"VPN profile '{source_name}' cloned to '{new_name}'.", "task")


    def _vpn_configure(self) -> None:
        name = self.vpn_profile_combo.currentText()
        if not name:
            self._show_message("Select a VPN profile to configure.", QMessageBox.Warning)
            return
        existing = self.vpn_profiles.get(name, "")
        new_path, ok = self._prompt_text("Configure VPN Profile", "Profile configuration path:", existing)
        if not ok or not new_path:
            return
        self.vpn_profiles[name] = new_path.strip()
        self.vpn_profile_path.setText(new_path.strip())
        self._save_vpn_profiles()
        self._load_vpn_profiles()
        self.append_log(f"VPN profile '{name}' updated.", "task")

    def _vpn_import(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(self, "Select VPN profile to import", os.getcwd(), "VPN Profiles (*.ovpn *.conf);;All Files (*)")
        if not file_path:
            return
        name = os.path.splitext(os.path.basename(file_path))[0]
        self.vpn_profiles[name] = file_path
        self.vpn_profile_path.setText(file_path)
        self._save_vpn_profiles()
        self._load_vpn_profiles()
        self.append_log(f"Imported VPN profile '{name}' from {file_path}.", "task")

    def _vpn_export(self) -> None:
        name = self.vpn_profile_combo.currentText()
        if not name:
            self._show_message("Select a VPN profile to export.", QMessageBox.Warning)
            return
        source = self.vpn_profiles.get(name)
        if not source or not os.path.exists(source):
            self._show_message("Configured VPN file is missing on disk.", QMessageBox.Warning)
            return
        destination, _ = QFileDialog.getSaveFileName(self, "Export VPN profile", os.path.join(os.getcwd(), f"{name}.ovpn"), "VPN Profiles (*.ovpn *.conf);;All Files (*)")
        if not destination:
            return
        try:
            self._copy_file(source, destination)
            self.append_log(f"VPN profile '{name}' exported to {destination}.", "success")
        except Exception as exc:
            self.append_log(f"Failed to export profile: {exc}", "error")

    def _vpn_selection_changed(self, name: str) -> None:
        if not hasattr(self, "vpn_profile_path"):
            return
        path = self.vpn_profiles.get(name, "") if name else ""
        self.vpn_profile_path.setText(path)

    def _prompt_text(self, title: str, label: str, text: str = "") -> tuple:
        new_text, ok = QInputDialog.getText(self, title, label, text=text)
        return new_text.strip(), bool(ok)

    def _copy_file(self, source: str, destination: str) -> None:
        shutil.copyfile(source, destination)

    def _show_message(self, message: str, icon: QMessageBox.Icon = QMessageBox.Information) -> None:
        QMessageBox(icon, "VPN Manager", message, QMessageBox.Ok, self).exec_()


def main() -> None:
    app = QApplication(sys.argv)
    window = FlatlineDixieMainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
