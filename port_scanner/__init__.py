"""
PyPortScanner - Hızlı, çok iş parçacıklı Python port tarayıcı

Kullanım:
    from port_scanner import PortScanner
    
    scanner = PortScanner(target="192.168.1.1", ports="1-1000")
    results = scanner.scan()
"""

from .scanner import PortScanner
from .services import get_service_name, COMMON_PORTS

__version__ = "1.0.0"
__author__ = "alikesk222"
__all__ = ["PortScanner", "get_service_name", "COMMON_PORTS"]
