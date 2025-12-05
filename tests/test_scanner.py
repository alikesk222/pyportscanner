"""
Port Scanner Unit Tests
"""

import pytest
import socket
from unittest.mock import patch, MagicMock
from port_scanner.scanner import PortScanner, ScanResult, ScanReport
from port_scanner.services import get_service_name, get_service_by_name, COMMON_PORTS


class TestServices:
    """Servis tanımlama testleri"""
    
    def test_get_service_name_known_port(self):
        """Bilinen port için servis adı döndürmeli"""
        assert get_service_name(80) == "http"
        assert get_service_name(443) == "https"
        assert get_service_name(22) == "ssh"
        assert get_service_name(3306) == "mysql"
    
    def test_get_service_name_unknown_port(self):
        """Bilinmeyen port için 'unknown' döndürmeli"""
        assert get_service_name(12345) == "unknown"
        assert get_service_name(65000) == "unknown"
    
    def test_get_service_by_name(self):
        """Servis adına göre port bulmalı"""
        http_ports = get_service_by_name("http")
        assert 80 in http_ports
        assert 8080 in http_ports
    
    def test_common_ports_not_empty(self):
        """COMMON_PORTS boş olmamalı"""
        assert len(COMMON_PORTS) > 50


class TestPortScanner:
    """Port tarayıcı testleri"""
    
    def test_parse_single_port(self):
        """Tek port parse edilmeli"""
        scanner = PortScanner(target="127.0.0.1", ports="80")
        assert scanner.ports == [80]
    
    def test_parse_port_list(self):
        """Port listesi parse edilmeli"""
        scanner = PortScanner(target="127.0.0.1", ports="22,80,443")
        assert scanner.ports == [22, 80, 443]
    
    def test_parse_port_range(self):
        """Port aralığı parse edilmeli"""
        scanner = PortScanner(target="127.0.0.1", ports="1-10")
        assert scanner.ports == list(range(1, 11))
    
    def test_parse_mixed_ports(self):
        """Karışık port formatı parse edilmeli"""
        scanner = PortScanner(target="127.0.0.1", ports="22,80-82,443")
        assert scanner.ports == [22, 80, 81, 82, 443]
    
    def test_invalid_port_raises_error(self):
        """Geçersiz port hata vermeli"""
        with pytest.raises(ValueError):
            PortScanner(target="127.0.0.1", ports="abc")
    
    def test_invalid_target_raises_error(self):
        """Geçersiz hedef hata vermeli"""
        with pytest.raises(ValueError):
            PortScanner(target="invalid.hostname.xyz123", ports="80")
    
    def test_resolve_localhost(self):
        """Localhost çözümlenmeli"""
        scanner = PortScanner(target="localhost", ports="80")
        assert scanner.ip_address == "127.0.0.1"


class TestScanResult:
    """Tarama sonucu testleri"""
    
    def test_scan_result_creation(self):
        """ScanResult oluşturulabilmeli"""
        result = ScanResult(port=80, state="open", service="http")
        assert result.port == 80
        assert result.state == "open"
        assert result.service == "http"


class TestScanReport:
    """Tarama raporu testleri"""
    
    def test_report_to_dict(self):
        """Rapor dictionary'e çevrilebilmeli"""
        from datetime import datetime
        report = ScanReport(
            target="localhost",
            ip_address="127.0.0.1",
            ports_scanned=10,
            open_ports=1,
            closed_ports=9,
            start_time=datetime.now(),
            end_time=datetime.now(),
            duration=1.0,
            results={80: ScanResult(port=80, state="open", service="http")}
        )
        data = report.to_dict()
        assert data["target"] == "localhost"
        assert "80" in data["results"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
