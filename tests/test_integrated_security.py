#!/usr/bin/env python3
"""
Tests for the integrated security module
"""

import pytest
from unittest.mock import patch, MagicMock
from flatline_dixie.checks.integrated_security import (
    IntegratedSecurity,
    SecurityResult,
    run_integrated_security_audit,
    run_integrated_security_hardening,
    get_integrated_security_summary
)


class TestIntegratedSecurity:
    """Test cases for the IntegratedSecurity class"""
    
    def test_initialization(self):
        """Test IntegratedSecurity initialization"""
        security = IntegratedSecurity(dry_run=True, parallel=False)
        assert security.dry_run is True
        assert security.parallel is False
        assert len(security.remote_apps) > 0
        assert len(security.blocked_ports) > 0
        assert len(security.media_patterns) > 0
    
    def test_security_result_creation(self):
        """Test SecurityResult dataclass creation"""
        result = SecurityResult(
            module="test",
            operation="test_op",
            success=True,
            message="Test message"
        )
        assert result.module == "test"
        assert result.operation == "test_op"
        assert result.success is True
        assert result.message == "Test message"
        assert isinstance(result.details, dict)
        assert result.timestamp is not None
    
    @patch('subprocess.run')
    def test_run_command_dry_run(self, mock_run):
        """Test command execution in dry run mode"""
        security = IntegratedSecurity(dry_run=True)
        rc, stdout, stderr = security._run_command("test command")
        
        # Should not execute in dry run mode
        mock_run.assert_not_called()
        assert rc == 0
        assert stdout == ""
        assert stderr == ""
    
    @patch('subprocess.run')
    def test_run_command_normal(self, mock_run):
        """Test command execution in normal mode"""
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "test output"
        mock_result.stderr = "test error"
        mock_run.return_value = mock_result
        
        security = IntegratedSecurity(dry_run=False)
        rc, stdout, stderr = security._run_command("test command")
        
        mock_run.assert_called_once()
        assert rc == 0
        assert stdout == "test output"
        assert stderr == "test error"
    
    @patch.object(IntegratedSecurity, '_run_command')
    def test_check_tool_caching(self, mock_run_command):
        """Test tool availability checking with caching"""
        mock_run_command.return_value = (0, "", "")
        
        security = IntegratedSecurity()
        
        # First call should check
        result1 = security._check_tool("test_tool")
        assert result1 is True
        assert mock_run_command.call_count == 1
        
        # Second call should use cache
        result2 = security._check_tool("test_tool")
        assert result2 is True
        assert mock_run_command.call_count == 1  # No additional calls
    
    @patch.object(IntegratedSecurity, '_run_command')
    def test_block_remote_linux(self, mock_run_command):
        """Test remote application blocking on Linux"""
        mock_run_command.return_value = (0, "", "")
        
        security = IntegratedSecurity(dry_run=False)
        # Reduce ports for testing
        security.blocked_ports = [22, 80]
        
        with patch.object(security, '_check_tool', return_value=True):
            result = security._block_remote_linux()
        
        assert result.success is True
        assert result.module == "remote_blocking"
        assert "iptables rules" in result.message
        assert "blocked_ports" in result.details
    
    @patch.object(IntegratedSecurity, '_run_command')
    def test_audit_media_processes(self, mock_run_command):
        """Test media process auditing"""
        # Mock ps aux output with some media processes
        mock_ps_output = """USER       PID %CPU %MEM    VSZ   RSS TTY      STAT START   TIME COMMAND
root         1  0.0  0.1   1234   567 ?        Ss   10:00   0:01 /sbin/init
user      1234  1.0  2.0   8888  1111 ?        S    10:01   0:05 /usr/bin/vlc --intf dummy
user      5678  0.5  1.5   7777   999 ?        S    10:02   0:02 ffmpeg -i input.mp4 output.avi"""
        
        mock_run_command.return_value = (0, mock_ps_output, "")
        
        security = IntegratedSecurity()
        result = security._audit_media_processes()
        
        assert result["success"] is True
        assert result["found"] == 2  # vlc and ffmpeg
        assert len(result["processes"]) == 2
    
    @patch.object(IntegratedSecurity, '_run_command')
    def test_get_listening_ports(self, mock_run_command):
        """Test listening ports detection"""
        # Mock ss output
        mock_ss_output = """Netid  State      Recv-Q Send-Q Local Address:Port               Peer Address:Port              
tcp    LISTEN     0      10     127.0.0.1:22                  *:*                   
tcp    LISTEN     0      50     *:80                          *:*                   
udp    UNCONN     0      0      *:53                          *:*"""
        
        mock_run_command.return_value = (0, mock_ss_output, "")
        
        security = IntegratedSecurity()
        ports = security._get_listening_ports()
        
        assert len(ports) == 3
        assert any(p["local_address"] == "127.0.0.1:22" for p in ports)
        assert any(p["local_address"] == "*:80" for p in ports)
        assert any(p["local_address"] == "*:53" for p in ports)
    
    @patch.object(IntegratedSecurity, '_run_command')
    def test_calculate_risk_score(self, mock_run_command):
        """Test risk score calculation"""
        security = IntegratedSecurity()
        
        # Mock audit data with high-risk ports
        audit_data = {
            "listening_ports": [
                {"local_address": "127.0.0.1:22", "protocol": "tcp"},  # SSH - high risk
                {"local_address": "*:3389", "protocol": "tcp"},        # RDP - high risk
                {"local_address": "*:8080", "protocol": "tcp"}         # Normal port
            ],
            "running_processes": [
                {"pid": "1234", "suspicious_keyword": "ssh"}
            ],
            "firewall_status": {
                "ufw": {"active": False},
                "firewalld": None,
                "iptables": {"available": True}
            }
        }
        
        risk_score = security._calculate_risk_score(audit_data)
        
        # Should have points for: high-risk ports (22, 3389), suspicious process, no firewall
        assert risk_score > 0
        assert risk_score <= 100
    
    def test_generate_recommendations(self):
        """Test security recommendations generation"""
        security = IntegratedSecurity()
        
        audit_data = {
            "listening_ports": [
                {"local_address": "127.0.0.1:22", "protocol": "tcp"}
            ],
            "running_processes": [
                {"pid": "1234", "suspicious_keyword": "ssh"}
            ],
            "firewall_status": {
                "ufw": {"active": False},
                "firewalld": None,
                "iptables": None
            }
        }
        
        recommendations = security._generate_recommendations(audit_data)
        
        assert len(recommendations) > 0
        assert any("port 22" in rec for rec in recommendations)
        assert any("firewall" in rec.lower() for rec in recommendations)
        assert any("remote access" in rec.lower() for rec in recommendations)
    
    @patch.object(IntegratedSecurity, 'run_comprehensive_security_audit')
    def test_run_integrated_security_audit(self, mock_audit):
        """Test the convenience function for security audit"""
        mock_result = SecurityResult(
            module="test",
            operation="audit",
            success=True,
            message="Test audit"
        )
        mock_audit.return_value = [mock_result]
        
        with patch.object(IntegratedSecurity, 'generate_security_report', return_value="Test report"):
            result = run_integrated_security_audit(dry_run=True)
        
        assert result["success"] is True
        assert "audit completed" in result["message"]
        assert "report" in result
        assert "results" in result
    
    @patch.object(IntegratedSecurity, 'run_full_security_hardening')
    def test_run_integrated_security_hardening(self, mock_hardening):
        """Test the convenience function for security hardening"""
        mock_result = SecurityResult(
            module="test",
            operation="hardening",
            success=True,
            message="Test hardening"
        )
        mock_hardening.return_value = [mock_result]
        
        with patch.object(IntegratedSecurity, 'generate_security_report', return_value="Test report"):
            result = run_integrated_security_hardening(dry_run=True, include_vpn=False)
        
        assert result["success"] is True
        assert "hardening completed" in result["message"]
        assert "report" in result
        assert "results" in result
    
    def test_get_integrated_security_summary(self):
        """Test the summary function"""
        summary = get_integrated_security_summary()
        
        assert isinstance(summary, str)
        assert "Integrated Security Module" in summary
        assert "Remote Application Blocking" in summary
        assert "Performance optimizations" in summary
        assert "Modules consolidated" in summary
    
    def test_generate_security_report(self):
        """Test security report generation"""
        security = IntegratedSecurity()
        
        results = [
            SecurityResult(
                module="test1",
                operation="op1",
                success=True,
                message="Success message",
                details={"key": "value"}
            ),
            SecurityResult(
                module="test2",
                operation="op2",
                success=False,
                message="Failed message"
            )
        ]
        
        report = security.generate_security_report(results)
        
        assert "FLATLINE DIXIE INTEGRATED SECURITY REPORT" in report
        assert "Total operations: 2" in report
        assert "Successful: 1" in report
        assert "Failed: 1" in report
        assert "SUCCESS" in report
        assert "FAILED" in report
        assert "RECOMMENDATIONS" in report


if __name__ == "__main__":
    pytest.main([__file__])