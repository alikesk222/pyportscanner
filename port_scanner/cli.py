"""
Komut satırı arayüzü
"""

import argparse
import sys
import os
from datetime import datetime

try:
    from colorama import init, Fore, Style
    init()
    COLORS_AVAILABLE = True
except ImportError:
    COLORS_AVAILABLE = False
    # Renk desteği yoksa boş string döndür
    class DummyColor:
        def __getattr__(self, name):
            return ""
    Fore = DummyColor()
    Style = DummyColor()

from . import __version__
from .scanner import PortScanner, ScanResult


# ASCII Art Banner
BANNER = f"""
{Fore.CYAN}╔══════════════════════════════════════════════════════════════╗
║                                                              ║
║  {Fore.WHITE}██████╗ ██╗   ██╗██████╗  ██████╗ ██████╗ ████████╗{Fore.CYAN}        ║
║  {Fore.WHITE}██╔══██╗╚██╗ ██╔╝██╔══██╗██╔═══██╗██╔══██╗╚══██╔══╝{Fore.CYAN}        ║
║  {Fore.WHITE}██████╔╝ ╚████╔╝ ██████╔╝██║   ██║██████╔╝   ██║{Fore.CYAN}           ║
║  {Fore.WHITE}██╔═══╝   ╚██╔╝  ██╔═══╝ ██║   ██║██╔══██╗   ██║{Fore.CYAN}           ║
║  {Fore.WHITE}██║        ██║   ██║     ╚██████╔╝██║  ██║   ██║{Fore.CYAN}           ║
║  {Fore.WHITE}╚═╝        ╚═╝   ╚═╝      ╚═════╝ ╚═╝  ╚═╝   ╚═╝{Fore.CYAN}           ║
║                                                              ║
║  {Fore.YELLOW}███████╗ ██████╗ █████╗ ███╗   ██╗███╗   ██╗███████╗██████╗{Fore.CYAN} ║
║  {Fore.YELLOW}██╔════╝██╔════╝██╔══██╗████╗  ██║████╗  ██║██╔════╝██╔══██╗{Fore.CYAN}║
║  {Fore.YELLOW}███████╗██║     ███████║██╔██╗ ██║██╔██╗ ██║█████╗  ██████╔╝{Fore.CYAN}║
║  {Fore.YELLOW}╚════██║██║     ██╔══██║██║╚██╗██║██║╚██╗██║██╔══╝  ██╔══██╗{Fore.CYAN}║
║  {Fore.YELLOW}███████║╚██████╗██║  ██║██║ ╚████║██║ ╚████║███████╗██║  ██║{Fore.CYAN}║
║  {Fore.YELLOW}╚══════╝ ╚═════╝╚═╝  ╚═╝╚═╝  ╚═══╝╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝{Fore.CYAN}║
║                                                              ║
║  {Fore.GREEN}v{__version__:<10}{Fore.WHITE}Hızlı, Çok İş Parçacıklı Port Tarayıcı{Fore.CYAN}        ║
╚══════════════════════════════════════════════════════════════╝{Style.RESET_ALL}
"""


def print_banner():
    """Banner'ı yazdırır"""
    print(BANNER)


def print_scan_info(target: str, ip: str, ports: str, threads: int, timeout: float):
    """Tarama bilgilerini yazdırır"""
    print(f"\n{Fore.WHITE}[*] Hedef      : {Fore.GREEN}{target}{Style.RESET_ALL}")
    print(f"{Fore.WHITE}[*] IP Adresi  : {Fore.GREEN}{ip}{Style.RESET_ALL}")
    print(f"{Fore.WHITE}[*] Portlar    : {Fore.GREEN}{ports}{Style.RESET_ALL}")
    print(f"{Fore.WHITE}[*] Thread     : {Fore.GREEN}{threads}{Style.RESET_ALL}")
    print(f"{Fore.WHITE}[*] Timeout    : {Fore.GREEN}{timeout}s{Style.RESET_ALL}")
    print(f"\n{Fore.YELLOW}[*] Tarama başlatılıyor...{Style.RESET_ALL}\n")


def print_result(port: int, result: ScanResult, verbose: bool = False):
    """Tek bir sonucu yazdırır"""
    if result.state == "open":
        banner_info = f"  {result.banner}" if result.banner else ""
        print(f"{Fore.GREEN}[+] Port {port:<5}/tcp  AÇIK    {result.service:<15}{banner_info}{Style.RESET_ALL}")
    elif verbose and result.state == "closed":
        print(f"{Fore.RED}[-] Port {port:<5}/tcp  KAPALI{Style.RESET_ALL}")
    elif verbose and result.state == "filtered":
        print(f"{Fore.YELLOW}[?] Port {port:<5}/tcp  FİLTRELİ{Style.RESET_ALL}")


def print_progress(scanned: int, total: int, port: int, result: ScanResult, verbose: bool):
    """İlerleme durumunu yazdırır"""
    percent = (scanned / total) * 100
    
    # Sadece açık portları veya verbose modda tüm sonuçları göster
    if result.state == "open" or verbose:
        print_result(port, result, verbose)
    
    # İlerleme çubuğu
    bar_width = 40
    filled = int(bar_width * scanned / total)
    bar = "█" * filled + "░" * (bar_width - filled)
    
    # Aynı satırda güncelle (sadece kapalı portlarda)
    if result.state != "open" and not verbose:
        print(f"\r{Fore.CYAN}[{bar}] {percent:.1f}% ({scanned}/{total}){Style.RESET_ALL}", end="", flush=True)


def print_summary(report, verbose: bool):
    """Özet bilgileri yazdırır"""
    print(f"\n\n{Fore.CYAN}{'━' * 64}{Style.RESET_ALL}")
    print(f"{Fore.GREEN}[✓] Tarama tamamlandı!{Style.RESET_ALL}")
    print(f"{Fore.WHITE}[*] Toplam  : {report.ports_scanned} port tarandı{Style.RESET_ALL}")
    print(f"{Fore.WHITE}[*] Açık    : {Fore.GREEN}{report.open_ports}{Style.RESET_ALL} | "
          f"{Fore.WHITE}Kapalı: {Fore.RED}{report.closed_ports}{Style.RESET_ALL}")
    print(f"{Fore.WHITE}[*] Süre    : {report.duration:.2f} saniye{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'━' * 64}{Style.RESET_ALL}\n")


def save_results(report, output_file: str):
    """Sonuçları dosyaya kaydeder"""
    ext = os.path.splitext(output_file)[1].lower()
    
    if ext == ".json":
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(report.to_json())
    else:
        # TXT formatı
        with open(output_file, "w", encoding="utf-8") as f:
            f.write(f"PyPortScanner Tarama Raporu\n")
            f.write(f"{'=' * 50}\n\n")
            f.write(f"Hedef: {report.target} ({report.ip_address})\n")
            f.write(f"Tarih: {report.start_time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Süre: {report.duration:.2f} saniye\n\n")
            f.write(f"Taranan Port: {report.ports_scanned}\n")
            f.write(f"Açık Port: {report.open_ports}\n\n")
            f.write(f"AÇIK PORTLAR\n")
            f.write(f"{'-' * 50}\n")
            
            for port, result in sorted(report.results.items()):
                if result.state == "open":
                    banner = f" - {result.banner}" if result.banner else ""
                    f.write(f"Port {port}/tcp - {result.service}{banner}\n")
    
    print(f"{Fore.GREEN}[+] Sonuçlar kaydedildi: {output_file}{Style.RESET_ALL}")


def create_parser() -> argparse.ArgumentParser:
    """Argparse parser oluşturur"""
    parser = argparse.ArgumentParser(
        prog="pyportscanner",
        description="Hızlı, çok iş parçacıklı Python port tarayıcı",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Örnekler:
  %(prog)s -t 192.168.1.1
  %(prog)s -t example.com -p 1-1000
  %(prog)s -t 192.168.1.1 -p 22,80,443,8080
  %(prog)s -t 192.168.1.1 -p 1-65535 -T 100 -o results.json
        """
    )
    
    parser.add_argument(
        "-t", "--target",
        required=True,
        help="Hedef IP adresi veya hostname"
    )
    
    parser.add_argument(
        "-p", "--ports",
        default="1-1024",
        help="Port aralığı (örn: 1-1000) veya liste (örn: 22,80,443). Varsayılan: 1-1024"
    )
    
    parser.add_argument(
        "-T", "--threads",
        type=int,
        default=50,
        help="Eşzamanlı thread sayısı. Varsayılan: 50"
    )
    
    parser.add_argument(
        "--timeout",
        type=float,
        default=1.0,
        help="Bağlantı zaman aşımı (saniye). Varsayılan: 1.0"
    )
    
    parser.add_argument(
        "-o", "--output",
        help="Çıktı dosyası (json veya txt)"
    )
    
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Detaylı çıktı modu"
    )
    
    parser.add_argument(
        "--no-banner",
        action="store_true",
        help="Banner grabbing'i devre dışı bırak"
    )
    
    parser.add_argument(
        "-q", "--quiet",
        action="store_true",
        help="Sessiz mod (sadece açık portları göster)"
    )
    
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}"
    )
    
    return parser


def main():
    """Ana fonksiyon"""
    parser = create_parser()
    args = parser.parse_args()
    
    # Banner
    if not args.quiet:
        print_banner()
    
    try:
        # Scanner oluştur
        scanner = PortScanner(
            target=args.target,
            ports=args.ports,
            threads=args.threads,
            timeout=args.timeout,
            grab_banner=not args.no_banner,
            verbose=args.verbose
        )
        
        # Tarama bilgilerini göster
        if not args.quiet:
            print_scan_info(
                args.target,
                scanner.ip_address,
                args.ports,
                scanner.threads,
                args.timeout
            )
        
        # İlerleme callback'i
        def progress_callback(port, result, scanned, total):
            if not args.quiet:
                print_progress(scanned, total, port, result, args.verbose)
        
        scanner.callback = progress_callback
        
        # Taramayı başlat
        report = scanner.scan()
        
        # Özet
        if not args.quiet:
            print_summary(report, args.verbose)
        else:
            # Sessiz modda sadece açık portları listele
            for port, result in sorted(report.results.items()):
                if result.state == "open":
                    print(f"{port}/tcp {result.service}")
        
        # Dosyaya kaydet
        if args.output:
            save_results(report, args.output)
        
    except ValueError as e:
        print(f"{Fore.RED}[!] Hata: {e}{Style.RESET_ALL}")
        sys.exit(1)
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}[!] Tarama iptal edildi.{Style.RESET_ALL}")
        sys.exit(0)
    except Exception as e:
        print(f"{Fore.RED}[!] Beklenmeyen hata: {e}{Style.RESET_ALL}")
        sys.exit(1)


if __name__ == "__main__":
    main()
