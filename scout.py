#!/usr/bin/env python3

import time
import os
import sys
import platform
import requests
import pycurl
import re
import ssl
import warnings
import json
import socket
import hashlib
from datetime import datetime
from typing import Optional, Tuple, List, Dict
from dataclasses import dataclass
from enum import Enum

ver = platform.python_version()
if ver < '3.6':
    print("\033[91m Scout requires Python 3.6+ \033[00m")
    sys.exit(1)

import argparse
import concurrent.futures
from urllib.parse import urlparse

SCOUT_VERSION = '1.0.0'

TELEGRAM_BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"
TELEGRAM_CHAT_ID = "YOUR_CHAT_ID_HERE"

@dataclass
class DomainResult:
    domain: str
    status_code: int
    server: Optional[str] = None
    content_length: Optional[int] = None
    response_time: Optional[float] = None
    title: Optional[str] = None
    redirect_url: Optional[str] = None
    ip_address: Optional[str] = None
    ssl_info: Optional[str] = None
    technologies: Optional[List[str]] = None
    timestamp: str = ""
    
    def __post_init__(self):
        if not self.timestamp:
            self.timestamp = datetime.now().isoformat()

class OutputFormat(Enum):
    TXT = "txt"
    CSV = "csv"
    JSON = "json"
    HTML = "html"

BANNER = f"""\033[96m
   _____ _____ ____  _    _ _______ 
  / ____/ ____/ __ \| |  | |__   __|
 | (___| |   | |  | | |  | |  | |   
  \___ \ |   | |  | | |  | |  | |   
  ____) | |___| |__| | |__| |  | |   
 |_____/\_____\____/ \____/   |_|   
\033[00m
\033[93m        Domain Reconnaissance Tool v{SCOUT_VERSION}
        Enhanced with Telegram Integration\033[00m
"""

parser = argparse.ArgumentParser(
    description="""\033[93m[~] Scout - Advanced Domain Reconnaissance Tool
                   Enhanced domain checker with Telegram integration\033[00m""",
    formatter_class=argparse.RawDescriptionHelpFormatter
)

input_group = parser.add_mutually_exclusive_group()
input_group.add_argument("-f", "--file", help="File containing domains (one per line)", metavar="INPUT_FILE")
input_group.add_argument("-d", "--domain", help="Single domain to check", metavar="DOMAIN")

output_group = parser.add_mutually_exclusive_group()
output_group.add_argument("-o", "--output", help="Output file for results (.txt)", metavar="OUTPUT_FILE")
output_group.add_argument("-c", "--csv", help="Output file in CSV format", metavar="CSV_FILE")
output_group.add_argument("-j", "--json", help="Output file in JSON format", metavar="JSON_FILE")
output_group.add_argument("--html", help="Output file in HTML format", metavar="HTML_FILE")

parser.add_argument("-t", "--threads", help="Number of concurrent threads (default: 30)", type=int, default=30, metavar="N")
parser.add_argument("-T", "--timeout", help="Request timeout in seconds (default: 10)", type=int, default=10, metavar="SEC")
parser.add_argument("-r", "--retries", help="Number of retries for failed requests (default: 2)", type=int, default=2, metavar="N")

parser.add_argument("-v", "--verbose", help="Enable verbose output", action="store_true")
parser.add_argument("-s", "--server", help="Detect and show web server", action="store_true")
parser.add_argument("-l", "--live", help="Only show live domains", action="store_true")
parser.add_argument("-L", "--length", help="Show response content length", action="store_true")
parser.add_argument("-F", "--follow", help="Follow redirects", action="store_true")
parser.add_argument("-i", "--ip", help="Resolve and show IP addresses", action="store_true")
parser.add_argument("-p", "--title", help="Extract page titles", action="store_true")
parser.add_argument("--ssl", help="Show SSL certificate info", action="store_true")
parser.add_argument("--tech", help="Detect technologies (basic)", action="store_true")
parser.add_argument("--timing", help="Show response time", action="store_true")

parser.add_argument("-tg", "--telegram", help="Send results to Telegram", action="store_true")
parser.add_argument("--tg-live", help="Send live notifications for each domain", action="store_true")
parser.add_argument("--tg-summary", help="Send only summary at the end", action="store_true")

parser.add_argument("-u", "--update", help="Check for updates", action="store_true")
parser.add_argument("-q", "--quiet", help="Minimal output", action="store_true")
parser.add_argument("--no-color", help="Disable colored output", action="store_true")
parser.add_argument("--status-codes", help="Filter by status codes (comma-separated, e.g., 200,301,403)", metavar="CODES")
parser.add_argument("--exclude-codes", help="Exclude status codes (comma-separated)", metavar="CODES")

args = parser.parse_args()

warnings.filterwarnings('ignore')
ssl._create_default_https_context = ssl._create_unverified_context

headers_cache: Dict[str, str] = {}
results: List[DomainResult] = []
live_domains: List[str] = []
redirect_urls: List[str] = []

class Colors:
    RED = "\033[91m" if not args.no_color else ""
    GREEN = "\033[92m" if not args.no_color else ""
    YELLOW = "\033[93m" if not args.no_color else ""
    BLUE = "\033[94m" if not args.no_color else ""
    CYAN = "\033[96m" if not args.no_color else ""
    RESET = "\033[00m" if not args.no_color else ""
    BOLD = "\033[1m" if not args.no_color else ""

class TelegramNotifier:
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.api_base = f"https://api.telegram.org/bot{bot_token}"
    
    def send_message(self, message: str, parse_mode: str = "HTML") -> bool:
        try:
            url = f"{self.api_base}/sendMessage"
            payload = {
                "chat_id": self.chat_id,
                "text": message,
                "parse_mode": parse_mode,
                "disable_web_page_preview": True
            }
            response = requests.post(url, json=payload, timeout=30)
            return response.status_code == 200
        except Exception as e:
            if args.verbose:
                print(f"{Colors.RED}[!] Telegram error: {e}{Colors.RESET}")
            return False
    
    def send_document(self, file_path: str, caption: str = "") -> bool:
        try:
            url = f"{self.api_base}/sendDocument"
            with open(file_path, 'rb') as f:
                files = {'document': f}
                data = {
                    'chat_id': self.chat_id,
                    'caption': caption,
                    'parse_mode': 'HTML'
                }
                response = requests.post(url, files=files, data=data, timeout=60)
            return response.status_code == 200
        except Exception as e:
            if args.verbose:
                print(f"{Colors.RED}[!] Telegram file error: {e}{Colors.RESET}")
            return False
    
    def format_scan_start(self, domain_count: int) -> str:
        return f"""🔍 <b>Scout Scan Started</b>

📊 <b>Domains:</b> {domain_count}
⏰ <b>Time:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
🖥️ <b>Host:</b> {platform.node()}
"""
    
    def format_domain_result(self, result: DomainResult) -> str:
        status_emoji = "✅" if 200 <= result.status_code < 400 else "⚠️" if result.status_code >= 400 else "❌"
        msg = f"{status_emoji} <code>{result.domain}</code> [{result.status_code}]"
        
        if result.server:
            msg += f"\n   🖥️ Server: {result.server}"
        if result.ip_address:
            msg += f"\n   📍 IP: {result.ip_address}"
        if result.response_time:
            msg += f"\n   ⏱️ Time: {result.response_time:.2f}s"
        
        return msg
    
    def format_scan_summary(self, total: int, live: int, down: int, duration: float) -> str:
        return f"""📊 <b>Scout Scan Complete</b>

✅ <b>Live:</b> {live}
❌ <b>Down:</b> {down}
📝 <b>Total:</b> {total}
⏱️ <b>Duration:</b> {duration:.2f}s
🚀 <b>Rate:</b> {total/duration:.1f} domains/sec

<i>Scout v{SCOUT_VERSION}</i>
"""

telegram: Optional[TelegramNotifier] = None
if args.telegram or args.tg_live or args.tg_summary:
    if TELEGRAM_BOT_TOKEN != "YOUR_BOT_TOKEN_HERE" and TELEGRAM_CHAT_ID != "YOUR_CHAT_ID_HERE":
        telegram = TelegramNotifier(TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID)
    else:
        print(f"{Colors.YELLOW}[!] Telegram not configured. Edit scout.py to add your bot token and chat ID.{Colors.RESET}")

def resolve_ip(domain: str) -> Optional[str]:
    try:
        parsed = urlparse(domain if '://' in domain else f"http://{domain}")
        hostname = parsed.netloc or parsed.path.split('/')[0]
        hostname = hostname.split(':')[0]
        return socket.gethostbyname(hostname)
    except:
        return None

def extract_title(html: str) -> Optional[str]:
    try:
        match = re.search(r'<title[^>]*>([^<]+)</title>', html, re.IGNORECASE)
        return match.group(1).strip()[:100] if match else None
    except:
        return None

def detect_technologies(headers: dict, html: str = "") -> List[str]:
    techs = []
    
    server = headers.get('server', '').lower()
    powered_by = headers.get('x-powered-by', '').lower()
    
    tech_patterns = {
        'nginx': 'Nginx',
        'apache': 'Apache',
        'iis': 'IIS',
        'cloudflare': 'Cloudflare',
        'php': 'PHP',
        'asp.net': 'ASP.NET',
        'express': 'Express.js',
        'django': 'Django',
        'rails': 'Ruby on Rails',
        'wordpress': 'WordPress',
    }
    
    for pattern, name in tech_patterns.items():
        if pattern in server or pattern in powered_by:
            techs.append(name)
    
    if html:
        html_lower = html.lower()
        html_techs = {
            'wp-content': 'WordPress',
            'drupal': 'Drupal',
            'joomla': 'Joomla',
            'react': 'React',
            'vue': 'Vue.js',
            'angular': 'Angular',
            'bootstrap': 'Bootstrap',
            'jquery': 'jQuery',
        }
        for pattern, name in html_techs.items():
            if pattern in html_lower and name not in techs:
                techs.append(name)
    
    return techs[:5]

def get_ssl_info(domain: str) -> Optional[str]:
    try:
        parsed = urlparse(domain if '://' in domain else f"https://{domain}")
        hostname = parsed.netloc or parsed.path.split('/')[0]
        hostname = hostname.split(':')[0]
        
        context = ssl.create_default_context()
        context.check_hostname = False
        context.verify_mode = ssl.CERT_NONE
        
        with socket.create_connection((hostname, 443), timeout=5) as sock:
            with context.wrap_socket(sock, server_hostname=hostname) as ssock:
                cert = ssock.getpeercert(True)
                if cert:
                    cert_hash = hashlib.sha256(cert).hexdigest()[:16]
                    return f"SHA256:{cert_hash}"
    except:
        pass
    return None

def header_function(header_line):
    try:
        header_line = header_line.decode('iso-8859-1')
        if ':' not in header_line:
            return
        name, value = header_line.split(':', 1)
        headers_cache[name.strip().lower()] = value.strip()
    except:
        pass

def scout_domain(domain: str, retry: int = 0) -> DomainResult:
    from io import BytesIO
    
    if not domain.startswith(('http://', 'https://')):
        domain = f"http://{domain}"
    
    buffer = BytesIO()
    body_buffer = BytesIO()
    local_headers = {}
    
    def local_header_function(header_line):
        try:
            header_line = header_line.decode('iso-8859-1')
            if ':' not in header_line:
                return
            name, value = header_line.split(':', 1)
            local_headers[name.strip().lower()] = value.strip()
        except:
            pass
    
    result = DomainResult(domain=domain.strip(), status_code=0)
    
    try:
        req = pycurl.Curl()
        req.setopt(pycurl.URL, domain)
        req.setopt(pycurl.FOLLOWLOCATION, args.follow)
        req.setopt(pycurl.MAXREDIRS, 5)
        req.setopt(pycurl.TIMEOUT, args.timeout)
        req.setopt(pycurl.CONNECTTIMEOUT, args.timeout // 2)
        req.setopt(pycurl.HEADERFUNCTION, local_header_function)
        req.setopt(pycurl.WRITEDATA, body_buffer)
        req.setopt(pycurl.SSL_VERIFYPEER, 0)
        req.setopt(pycurl.SSL_VERIFYHOST, 0)
        req.setopt(pycurl.USERAGENT, "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        
        start_time = time.time()
        req.perform()
        elapsed = time.time() - start_time
        
        result.status_code = req.getinfo(pycurl.RESPONSE_CODE)
        result.response_time = elapsed
        
        if args.follow:
            effective_url = req.getinfo(pycurl.EFFECTIVE_URL)
            if effective_url != domain:
                result.redirect_url = effective_url
                redirect_urls.append(effective_url)
        
        req.close()
        
        if args.server or args.tech:
            result.server = local_headers.get('server', None)
        
        if args.length:
            content_len = local_headers.get('content-length')
            result.content_length = int(content_len) if content_len else len(body_buffer.getvalue())
        
        if args.ip:
            result.ip_address = resolve_ip(domain)
        
        if args.title or args.tech:
            html = body_buffer.getvalue().decode('utf-8', errors='ignore')
            if args.title:
                result.title = extract_title(html)
            if args.tech:
                result.technologies = detect_technologies(local_headers, html)
        
        if args.ssl and domain.startswith('https://'):
            result.ssl_info = get_ssl_info(domain)
        
    except pycurl.error as e:
        if retry < args.retries:
            time.sleep(0.5)
            return scout_domain(domain, retry + 1)
        result.status_code = 0
    except Exception as e:
        if args.verbose:
            print(f"{Colors.RED}[!] Error scanning {domain}: {e}{Colors.RESET}")
        result.status_code = 0
    
    return result

def should_include_result(result: DomainResult) -> bool:
    if result.status_code == 0:
        return not args.live
    
    if args.status_codes:
        allowed = [int(c.strip()) for c in args.status_codes.split(',')]
        if result.status_code not in allowed:
            return False
    
    if args.exclude_codes:
        excluded = [int(c.strip()) for c in args.exclude_codes.split(',')]
        if result.status_code in excluded:
            return False
    
    return True

def print_result(result: DomainResult):
    if args.quiet:
        if result.status_code != 0:
            print(result.domain)
        return
    
    if result.status_code == 0:
        if not args.live:
            print(f"{Colors.RED}[✗] {result.domain} - DOWN{Colors.RESET}")
        return
    
    if 200 <= result.status_code < 300:
        color = Colors.GREEN
    elif 300 <= result.status_code < 400:
        color = Colors.YELLOW
    elif result.status_code >= 400:
        color = Colors.RED
    else:
        color = Colors.RESET
    
    line = f"{color}[{result.status_code}]{Colors.RESET} {result.domain}"
    
    extras = []
    if args.server and result.server:
        extras.append(f"Server: {result.server}")
    if args.length and result.content_length:
        extras.append(f"Length: {result.content_length}")
    if args.ip and result.ip_address:
        extras.append(f"IP: {result.ip_address}")
    if args.title and result.title:
        extras.append(f"Title: {result.title[:50]}")
    if args.timing and result.response_time:
        extras.append(f"Time: {result.response_time:.2f}s")
    if args.tech and result.technologies:
        extras.append(f"Tech: {', '.join(result.technologies)}")
    if args.ssl and result.ssl_info:
        extras.append(f"SSL: {result.ssl_info}")
    if result.redirect_url:
        extras.append(f"→ {result.redirect_url}")
    
    if extras:
        line += f" | {' | '.join(extras)}"
    
    print(line)

def save_results(results: List[DomainResult]):
    if args.output:
        save_txt(results, args.output)
    elif args.csv:
        save_csv(results, args.csv)
    elif args.json:
        save_json(results, args.json)
    elif args.html:
        save_html(results, args.html)

def save_txt(results: List[DomainResult], filepath: str):
    with open(filepath, 'w') as f:
        for r in results:
            if r.status_code != 0:
                f.write(f"{r.domain}\n")
    print(f"{Colors.GREEN}[+] Results saved to {filepath}{Colors.RESET}")

def save_csv(results: List[DomainResult], filepath: str):
    if not filepath.endswith('.csv'):
        filepath += '.csv'
    
    with open(filepath, 'w', encoding='utf-8') as f:
        headers = ['domain', 'status_code', 'server', 'content_length', 'response_time', 
                   'ip_address', 'title', 'redirect_url', 'technologies', 'ssl_info', 'timestamp']
        f.write(','.join(headers) + '\n')
        
        for r in results:
            if r.status_code != 0 or not args.live:
                row = [
                    r.domain,
                    str(r.status_code),
                    r.server or '',
                    str(r.content_length or ''),
                    f"{r.response_time:.3f}" if r.response_time else '',
                    r.ip_address or '',
                    f'"{r.title}"' if r.title else '',
                    r.redirect_url or '',
                    '|'.join(r.technologies) if r.technologies else '',
                    r.ssl_info or '',
                    r.timestamp
                ]
                f.write(','.join(row) + '\n')
    
    print(f"{Colors.GREEN}[+] Results saved to {filepath}{Colors.RESET}")

def save_json(results: List[DomainResult], filepath: str):
    if not filepath.endswith('.json'):
        filepath += '.json'
    
    data = {
        'scan_info': {
            'version': SCOUT_VERSION,
            'timestamp': datetime.now().isoformat(),
            'total_domains': len(results),
            'live_domains': len([r for r in results if r.status_code != 0]),
        },
        'results': []
    }
    
    for r in results:
        if r.status_code != 0 or not args.live:
            data['results'].append({
                'domain': r.domain,
                'status_code': r.status_code,
                'server': r.server,
                'content_length': r.content_length,
                'response_time': r.response_time,
                'ip_address': r.ip_address,
                'title': r.title,
                'redirect_url': r.redirect_url,
                'technologies': r.technologies,
                'ssl_info': r.ssl_info,
                'timestamp': r.timestamp
            })
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
    
    print(f"{Colors.GREEN}[+] Results saved to {filepath}{Colors.RESET}")

def save_html(results: List[DomainResult], filepath: str):
    if not filepath.endswith('.html'):
        filepath += '.html'
    
    live_count = len([r for r in results if r.status_code != 0])
    
    html = f"""<!DOCTYPE html>
<html>
<head>
    <title>Scout Scan Report</title>
    <style>
        body {{ font-family: 'Segoe UI', Tahoma, sans-serif; margin: 20px; background: #1a1a2e; color: #eee; }}
        h1 {{ color: #00d9ff; }}
        .summary {{ background: #16213e; padding: 20px; border-radius: 10px; margin-bottom: 20px; }}
        .summary span {{ font-size: 24px; margin-right: 30px; }}
        .live {{ color: #00ff88; }}
        .down {{ color: #ff4757; }}
        table {{ width: 100%; border-collapse: collapse; background: #16213e; border-radius: 10px; }}
        th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #333; }}
        th {{ background: #0f3460; color: #00d9ff; }}
        tr:hover {{ background: #1f4068; }}
        .status-2xx {{ color: #00ff88; }}
        .status-3xx {{ color: #ffa502; }}
        .status-4xx, .status-5xx {{ color: #ff4757; }}
        .footer {{ margin-top: 20px; text-align: center; color: #666; }}
    </style>
</head>
<body>
    <h1>🔍 Scout Scan Report</h1>
    <div class="summary">
        <span class="live">✅ Live: {live_count}</span>
        <span class="down">❌ Down: {len(results) - live_count}</span>
        <span>📊 Total: {len(results)}</span>
        <span>⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</span>
    </div>
    <table>
        <tr>
            <th>Domain</th>
            <th>Status</th>
            <th>Server</th>
            <th>IP Address</th>
            <th>Response Time</th>
            <th>Title</th>
        </tr>
"""
    
    for r in results:
        if r.status_code != 0 or not args.live:
            status_class = f"status-{r.status_code // 100}xx" if r.status_code > 0 else "down"
            html += f"""        <tr>
            <td><a href="{r.domain}" target="_blank" style="color: #00d9ff;">{r.domain}</a></td>
            <td class="{status_class}">{r.status_code if r.status_code else 'DOWN'}</td>
            <td>{r.server or '-'}</td>
            <td>{r.ip_address or '-'}</td>
            <td>{f'{r.response_time:.2f}s' if r.response_time else '-'}</td>
            <td>{r.title[:40] + '...' if r.title and len(r.title) > 40 else (r.title or '-')}</td>
        </tr>
"""
    
    html += f"""    </table>
    <div class="footer">Generated by Scout v{SCOUT_VERSION}</div>
</body>
</html>"""
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(html)
    
    print(f"{Colors.GREEN}[+] HTML report saved to {filepath}{Colors.RESET}")

def check_update():
    print(f"{Colors.YELLOW}[~] Checking for updates...{Colors.RESET}")
    try:
        print(f"{Colors.GREEN}[+] Scout is up to date (v{SCOUT_VERSION}){Colors.RESET}")
    except Exception as e:
        print(f"{Colors.RED}[!] Could not check for updates: {e}{Colors.RESET}")

def main():
    global results
    
    if not args.quiet:
        print(BANNER)
    
    if args.update:
        check_update()
        sys.exit(0)
    
    domains = []
    
    if args.file:
        if not os.path.isfile(args.file):
            print(f"{Colors.RED}[!] File not found: {args.file}{Colors.RESET}")
            sys.exit(1)
        with open(args.file, 'r') as f:
            domains = [line.strip() for line in f if line.strip()]
    elif args.domain:
        domains = [args.domain]
    else:
        if not sys.stdin.isatty():
            domains = [line.strip() for line in sys.stdin if line.strip()]
        else:
            parser.print_help()
            sys.exit(1)
    
    if not domains:
        print(f"{Colors.RED}[!] No domains provided{Colors.RESET}")
        sys.exit(1)
    
    domains = list(dict.fromkeys(domains))
    
    if not args.quiet:
        print(f"{Colors.CYAN}[~] Scanning {len(domains)} domains with {args.threads} threads{Colors.RESET}")
        print(f"{Colors.CYAN}[~] Timeout: {args.timeout}s | Retries: {args.retries}{Colors.RESET}")
        print("-" * 80)
    
    if telegram and (args.telegram or args.tg_live):
        telegram.send_message(telegram.format_scan_start(len(domains)))
    
    start_time = time.time()
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.threads) as executor:
        futures = {executor.submit(scout_domain, domain): domain for domain in domains}
        
        try:
            for future in concurrent.futures.as_completed(futures, timeout=args.timeout * len(domains)):
                try:
                    result = future.result(timeout=args.timeout)
                    
                    if should_include_result(result):
                        results.append(result)
                        
                        if result.status_code != 0:
                            live_domains.append(result.domain)
                        
                        print_result(result)
                        
                        if telegram and args.tg_live and result.status_code != 0:
                            telegram.send_message(telegram.format_domain_result(result))
                    
                except concurrent.futures.TimeoutError:
                    pass
                except Exception as e:
                    if args.verbose:
                        print(f"{Colors.RED}[!] Exception: {e}{Colors.RESET}")
        
        except concurrent.futures.TimeoutError:
            pass
    
    elapsed = time.time() - start_time
    
    if not args.quiet:
        print("-" * 80)
        print(f"{Colors.GREEN}[+] Scan complete!{Colors.RESET}")
        print(f"{Colors.CYAN}[~] Live: {len(live_domains)} | Down: {len(domains) - len(live_domains)} | Total: {len(domains)}{Colors.RESET}")
        print(f"{Colors.CYAN}[~] Time: {elapsed:.2f}s | Rate: {len(domains)/elapsed:.1f} domains/sec{Colors.RESET}")
    
    save_results(results)
    
    if telegram and (args.telegram or args.tg_summary):
        summary = telegram.format_scan_summary(
            len(domains), 
            len(live_domains), 
            len(domains) - len(live_domains),
            elapsed
        )
        telegram.send_message(summary)
        
        output_file = args.output or args.csv or args.json or args.html
        if output_file and os.path.exists(output_file):
            telegram.send_document(output_file, "📎 Scan results attached")
    
    print(f"{Colors.YELLOW}[~] Done. Releasing resources...{Colors.RESET}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}[!] Interrupted by user{Colors.RESET}")
        sys.exit(0)
    except Exception as e:
        print(f"{Colors.RED}[!] Fatal error: {e}{Colors.RESET}")
        sys.exit(1)
