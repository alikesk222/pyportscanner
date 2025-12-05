"""
Ana port tarama motoru
"""

import socket
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List, Optional, Tuple, Union
from dataclasses import dataclass, field
from datetime import datetime
import time
import json

from .services import get_service_name


@dataclass
class ScanResult:
    """Tek bir port için tarama sonucu"""
    port: int
    state: str  # 'open', 'closed', 'filtered'
    service: str = "unknown"
    banner: str = ""
    response_time: float = 0.0


@dataclass
class ScanReport:
    """Tam tarama raporu"""
    target: str
    ip_address: str
    ports_scanned: int
    open_ports: int
    closed_ports: int
    start_time: datetime
    end_time: datetime
    duration: float
    results: Dict[int, ScanResult] = field(default_factory=dict)
    
    def to_dict(self) -> dict:
        """Raporu dictionary'e çevirir"""
        return {
            "target": self.target,
            "ip_address": self.ip_address,
            "scan_info": {
                "ports_scanned": self.ports_scanned,
                "open_ports": self.open_ports,
                "closed_ports": self.closed_ports,
                "start_time": self.start_time.isoformat(),
                "end_time": self.end_time.isoformat(),
                "duration_seconds": round(self.duration, 2)
            },
            "results": {
                str(port): {
                    "state": result.state,
                    "service": result.service,
                    "banner": result.banner,
                    "response_time_ms": round(result.response_time * 1000, 2)
                }
                for port, result in self.results.items()
                if result.state == "open"
            }
        }
    
    def to_json(self, indent: int = 2) -> str:
        """Raporu JSON formatına çevirir"""
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)


class PortScanner:
    """
    Çok iş parçacıklı TCP port tarayıcı
    
    Kullanım:
        scanner = PortScanner(target="192.168.1.1", ports="1-1000")
        report = scanner.scan()
        
        for port, result in report.results.items():
            if result.state == 'open':
                print(f"Port {port}: {result.service}")
    """
    
    def __init__(
        self,
        target: str,
        ports: str = "1-1024",
        threads: int = 50,
        timeout: float = 1.0,
        grab_banner: bool = True,
        verbose: bool = False,
        callback: Optional[callable] = None
    ):
        """
        Port tarayıcı oluşturur
        
        Args:
            target: Hedef IP adresi veya hostname
            ports: Port aralığı (örn: "1-1000") veya liste (örn: "22,80,443")
            threads: Eşzamanlı thread sayısı
            timeout: Bağlantı zaman aşımı (saniye)
            grab_banner: Banner bilgisi toplama
            verbose: Detaylı çıktı
            callback: Her port tarandıktan sonra çağrılacak fonksiyon
        """
        self.target = target
        self.ports = self._parse_ports(ports)
        self.threads = min(threads, len(self.ports))  # Port sayısından fazla thread olmasın
        self.timeout = timeout
        self.grab_banner = grab_banner
        self.verbose = verbose
        self.callback = callback
        
        # IP adresini çöz
        self.ip_address = self._resolve_target()
        
        # Sonuçlar
        self._results: Dict[int, ScanResult] = {}
        self._lock = threading.Lock()
        self._scanned_count = 0
        
    def _resolve_target(self) -> str:
        """Hedefi IP adresine çözer"""
        try:
            return socket.gethostbyname(self.target)
        except socket.gaierror:
            raise ValueError(f"Hedef çözümlenemedi: {self.target}")
    
    def _parse_ports(self, ports: str) -> List[int]:
        """
        Port string'ini listeye çevirir
        
        Desteklenen formatlar:
            - "80" -> [80]
            - "80,443,8080" -> [80, 443, 8080]
            - "1-1000" -> [1, 2, ..., 1000]
            - "22,80,443,8000-8100" -> [22, 80, 443, 8000, 8001, ..., 8100]
        """
        port_list = []
        
        for part in ports.split(","):
            part = part.strip()
            if "-" in part:
                # Aralık
                try:
                    start, end = map(int, part.split("-"))
                    if start > end:
                        start, end = end, start
                    # Port numarası kontrolü
                    start = max(1, start)
                    end = min(65535, end)
                    port_list.extend(range(start, end + 1))
                except ValueError:
                    raise ValueError(f"Geçersiz port aralığı: {part}")
            else:
                # Tek port
                try:
                    port = int(part)
                    if 1 <= port <= 65535:
                        port_list.append(port)
                    else:
                        raise ValueError(f"Port numarası 1-65535 arasında olmalı: {port}")
                except ValueError:
                    raise ValueError(f"Geçersiz port numarası: {part}")
        
        # Tekrar edenleri kaldır ve sırala
        return sorted(list(set(port_list)))
    
    def _grab_banner(self, sock: socket.socket, port: int) -> str:
        """Servisten banner bilgisi almaya çalışır"""
        if not self.grab_banner:
            return ""
            
        try:
            # HTTP için özel istek
            if port in [80, 8080, 8000, 8888, 3000]:
                sock.send(b"HEAD / HTTP/1.0\r\n\r\n")
            elif port == 443:
                return ""  # SSL gerektirir, şimdilik atla
            else:
                # Genel banner grabbing
                sock.send(b"\r\n")
            
            sock.settimeout(1.0)
            banner = sock.recv(1024).decode('utf-8', errors='ignore').strip()
            
            # İlk satırı al
            if banner:
                first_line = banner.split('\n')[0].strip()
                return first_line[:100]  # Maximum 100 karakter
                
        except (socket.timeout, socket.error, UnicodeDecodeError):
            pass
            
        return ""
    
    def _scan_port(self, port: int) -> ScanResult:
        """
        Tek bir portu tarar
        
        Args:
            port: Taranacak port numarası
            
        Returns:
            ScanResult objesi
        """
        start_time = time.time()
        
        try:
            # TCP socket oluştur
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            
            # Bağlan
            result = sock.connect_ex((self.ip_address, port))
            response_time = time.time() - start_time
            
            if result == 0:
                # Port açık
                service = get_service_name(port)
                banner = self._grab_banner(sock, port)
                
                sock.close()
                
                return ScanResult(
                    port=port,
                    state="open",
                    service=service,
                    banner=banner,
                    response_time=response_time
                )
            else:
                sock.close()
                return ScanResult(
                    port=port,
                    state="closed",
                    response_time=response_time
                )
                
        except socket.timeout:
            return ScanResult(
                port=port,
                state="filtered",
                response_time=time.time() - start_time
            )
        except socket.error:
            return ScanResult(
                port=port,
                state="closed",
                response_time=time.time() - start_time
            )
    
    def _worker(self, port: int) -> Tuple[int, ScanResult]:
        """Thread worker fonksiyonu"""
        result = self._scan_port(port)
        
        with self._lock:
            self._scanned_count += 1
            self._results[port] = result
            
            if self.callback:
                self.callback(port, result, self._scanned_count, len(self.ports))
        
        return port, result
    
    def scan(self) -> ScanReport:
        """
        Taramayı başlatır ve sonuçları döndürür
        
        Returns:
            ScanReport objesi
        """
        start_time = datetime.now()
        
        # Thread havuzu ile tara
        with ThreadPoolExecutor(max_workers=self.threads) as executor:
            futures = {executor.submit(self._worker, port): port for port in self.ports}
            
            for future in as_completed(futures):
                try:
                    future.result()
                except Exception as e:
                    if self.verbose:
                        print(f"Hata: {e}")
        
        end_time = datetime.now()
        duration = (end_time - start_time).total_seconds()
        
        # İstatistikleri hesapla
        open_ports = sum(1 for r in self._results.values() if r.state == "open")
        closed_ports = sum(1 for r in self._results.values() if r.state == "closed")
        
        return ScanReport(
            target=self.target,
            ip_address=self.ip_address,
            ports_scanned=len(self.ports),
            open_ports=open_ports,
            closed_ports=closed_ports,
            start_time=start_time,
            end_time=end_time,
            duration=duration,
            results=self._results
        )
    
    def scan_async(self, callback: callable) -> None:
        """
        Asenkron tarama başlatır
        
        Args:
            callback: Her sonuç için çağrılacak fonksiyon
                      callback(port: int, result: ScanResult)
        """
        self.callback = callback
        return self.scan()


def quick_scan(target: str, ports: str = "1-1024") -> Dict[int, str]:
    """
    Hızlı tarama için yardımcı fonksiyon
    
    Args:
        target: Hedef IP veya hostname
        ports: Port aralığı
        
    Returns:
        Açık portların dict'i {port: service_name}
    """
    scanner = PortScanner(target=target, ports=ports, grab_banner=False)
    report = scanner.scan()
    
    return {
        port: result.service 
        for port, result in report.results.items() 
        if result.state == "open"
    }
