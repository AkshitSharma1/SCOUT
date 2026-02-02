# Scout

Advanced domain reconnaissance tool with Telegram integration.

## Documentation Index

| Document                             | Description                  |
| ------------------------------------ | ---------------------------- |
| [README.md](README.md)               | Overview and installation    |
| [docs/USAGE.md](docs/USAGE.md)       | Usage guide and examples     |
| [docs/FLAGS.md](docs/FLAGS.md)       | Command-line flags reference |
| [docs/TELEGRAM.md](docs/TELEGRAM.md) | Telegram configuration       |
| [docs/OUTPUT.md](docs/OUTPUT.md)     | Output formats specification |

---

## Overview

Scout is a multithreaded domain reconnaissance tool that provides:

- Domain and subdomain status verification
- Web server and technology detection
- IP address resolution
- Page title extraction
- Telegram notification integration
- Multiple output format support

## Installation

### Installation

```bash
git clone https://github.com/akshitsharma1/scout.git
cd scout
pip install -r requirements.txt
```

### Basic Usage

```bash
python scout.py -f domains.txt -l

cat subdomains.txt | python scout.py -l

python scout.py -d example.com -v
```

### With Telegram

```bash
python scout.py -f domains.txt -l -tg
```

## Requirements

- Python 3.6+
- pycurl
- requests

## Features

| Feature              | Flag     | Description                  |
| -------------------- | -------- | ---------------------------- |
| Live Only            | `-l`     | Show only responding domains |
| Server Detection     | `-s`     | Show web server information  |
| IP Resolution        | `-i`     | Resolve domain IP addresses  |
| Page Titles          | `-p`     | Extract HTML page titles     |
| Technology Detection | `--tech` | Detect web technologies      |
| Telegram Integration | `-tg`    | Send results to Telegram     |
| JSON Export          | `-j`     | Export data as JSON          |
| HTML Reports         | `--html` | Generate HTML reports        |

## Documentation

1. [Usage Guide](docs/USAGE.md) - Detailed examples and workflows
2. [Flags Reference](docs/FLAGS.md) - Complete command-line options
3. [Telegram Setup](docs/TELEGRAM.md) - Notification configuration
4. [Output Formats](docs/OUTPUT.md) - Data export options

## License

MIT License - See [LICENSE](LICENSE) file
