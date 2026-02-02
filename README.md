# Scout Documentation

Welcome to Scout - an advanced domain reconnaissance tool with Telegram integration.

## 📚 Documentation Index

| Document                             | Description                          |
| ------------------------------------ | ------------------------------------ |
| [README.md](README.md)               | This file - Overview and quick start |
| [docs/USAGE.md](docs/USAGE.md)       | Complete usage guide with examples   |
| [docs/FLAGS.md](docs/FLAGS.md)       | All command-line flags reference     |
| [docs/TELEGRAM.md](docs/TELEGRAM.md) | Telegram setup and configuration     |
| [docs/OUTPUT.md](docs/OUTPUT.md)     | Output formats and examples          |

---

## 🔍 What is Scout?

Scout is a high-performance, multithreaded domain reconnaissance tool that:

- Checks if domains/subdomains are alive
- Detects web servers and technologies
- Resolves IP addresses
- Extracts page titles
- Sends notifications via Telegram
- Exports results in multiple formats

## ⚡ Quick Start

### Installation

```bash
git clone https://github.com/yourusername/scout.git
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

## 📋 Requirements

- Python 3.6+
- pycurl
- requests

## 🚀 Features at a Glance

| Feature          | Flag     | Description                  |
| ---------------- | -------- | ---------------------------- |
| Live Only        | `-l`     | Show only responding domains |
| Server Detection | `-s`     | Show web server info         |
| IP Resolution    | `-i`     | Resolve domain IPs           |
| Page Titles      | `-p`     | Extract HTML titles          |
| Tech Detection   | `--tech` | Detect technologies          |
| Telegram         | `-tg`    | Send to Telegram             |
| JSON Output      | `-j`     | Export as JSON               |
| HTML Report      | `--html` | Generate HTML report         |

## 📖 Next Steps

1. Read the [Usage Guide](docs/USAGE.md) for detailed examples
2. Check [All Flags](docs/FLAGS.md) for complete reference
3. Setup [Telegram Integration](docs/TELEGRAM.md)
4. Learn about [Output Formats](docs/OUTPUT.md)

## 📜 License

MIT License - See [LICENSE](LICENSE) file
