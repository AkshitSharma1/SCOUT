# Scout Command-Line Flags Reference

Complete reference for all Scout command-line options.

[← Back to README](../README.md) | [← Usage Guide](USAGE.md) | [Telegram Setup →](TELEGRAM.md)

---

## Quick Reference

```
scout [-h] [-f FILE | -d DOMAIN] [-o FILE | -c FILE | -j FILE | --html FILE]
      [-t N] [-T SEC] [-r N] [-v] [-s] [-l] [-L] [-F] [-i] [-p]
      [--ssl] [--tech] [--timing] [-tg] [--tg-live] [--tg-summary]
      [-u] [-q] [--no-color] [--status-codes CODES] [--exclude-codes CODES]
```

---

## Input Options

| Flag | Long Form  | Argument | Description                                  |
| ---- | ---------- | -------- | -------------------------------------------- |
| `-f` | `--file`   | `FILE`   | Input file containing domains (one per line) |
| `-d` | `--domain` | `DOMAIN` | Single domain to scan                        |
|      |            | stdin    | Pipe domains via standard input              |

**Notes:**

- `-f` and `-d` are mutually exclusive
- If neither is provided, Scout reads from stdin

**Examples:**

```bash
scout -f domains.txt
scout -d example.com
cat domains.txt | scout
```

---

## Output Options

| Flag | Long Form  | Argument | Description                       |
| ---- | ---------- | -------- | --------------------------------- |
| `-o` | `--output` | `FILE`   | Save results as plain text (.txt) |
| `-c` | `--csv`    | `FILE`   | Save results as CSV spreadsheet   |
| `-j` | `--json`   | `FILE`   | Save results as JSON              |
|      | `--html`   | `FILE`   | Generate HTML report              |

**Notes:**

- Output options are mutually exclusive
- Results still print to console unless `-q` is used

**Examples:**

```bash
scout -f domains.txt -o live.txt
scout -f domains.txt -c results.csv
scout -f domains.txt -j data.json
scout -f domains.txt --html report.html
```

---

## Scan Options

| Flag | Long Form   | Argument | Default | Description                     |
| ---- | ----------- | -------- | ------- | ------------------------------- |
| `-t` | `--threads` | `N`      | 30      | Number of concurrent threads    |
| `-T` | `--timeout` | `SEC`    | 10      | Request timeout in seconds      |
| `-r` | `--retries` | `N`      | 2       | Retry count for failed requests |

**Examples:**

```bash
scout -f domains.txt -t 100
scout -f domains.txt -T 5
scout -f domains.txt -r 3
scout -f domains.txt -t 50 -T 8 -r 1
```

---

## Feature Flags

| Flag | Long Form   | Description                     |
| ---- | ----------- | ------------------------------- |
| `-v` | `--verbose` | Show detailed output and errors |
| `-s` | `--server`  | Detect and display web server   |
| `-l` | `--live`    | Only show/save live domains     |
| `-L` | `--length`  | Show response content length    |
| `-F` | `--follow`  | Follow HTTP redirects           |
| `-i` | `--ip`      | Resolve and show IP addresses   |
| `-p` | `--title`   | Extract and show page titles    |
|      | `--ssl`     | Show SSL certificate info       |
|      | `--tech`    | Detect technologies             |
|      | `--timing`  | Show response time              |

**Examples:**

```bash
scout -f domains.txt -l
scout -f domains.txt -s -i -p
scout -f domains.txt -l -s -i -p --tech --timing
scout -f domains.txt -l -F
scout -f domains.txt -v -s -L
```

---

## Telegram Options

| Flag  | Long Form      | Description                             |
| ----- | -------------- | --------------------------------------- |
| `-tg` | `--telegram`   | Send scan start and summary to Telegram |
|       | `--tg-live`    | Send notification for each live domain  |
|       | `--tg-summary` | Send only final summary                 |

**Notes:**

- Requires bot token and chat ID configured in scout.py
- `--tg-live` can generate many messages for large scans

**Examples:**

```bash
scout -f domains.txt -l -tg
scout -f domains.txt -l --tg-live
scout -f domains.txt -l --tg-summary
```

---

## Filter Options

| Flag | Long Form         | Argument | Description                  |
| ---- | ----------------- | -------- | ---------------------------- |
|      | `--status-codes`  | `CODES`  | Only show these status codes |
|      | `--exclude-codes` | `CODES`  | Exclude these status codes   |

**Notes:**

- Provide comma-separated list of codes
- Can use with or without `-l` flag

**Examples:**

```bash
scout -f domains.txt --status-codes 200
scout -f domains.txt --status-codes 200,301,302
scout -f domains.txt --exclude-codes 404,500,503
scout -f domains.txt -l --status-codes 200 --exclude-codes 403
```

---

## Utility Options

| Flag | Long Form    | Description                   |
| ---- | ------------ | ----------------------------- |
| `-h` | `--help`     | Show help message and exit    |
| `-u` | `--update`   | Check for updates             |
| `-q` | `--quiet`    | Minimal output (domains only) |
|      | `--no-color` | Disable colored output        |

**Examples:**

```bash
scout --help
scout -u
scout -f domains.txt -l -q
scout -f domains.txt --no-color
```

---

## Flag Combinations

### Minimal Fast Scan

```bash
scout -f domains.txt -l -q -t 100
```

### Full Reconnaissance

```bash
scout -f domains.txt -l -s -i -p --tech --ssl --timing -v
```

### Pipeline Friendly

```bash
scout -f domains.txt -l -q --no-color
```

### With Notifications and Output

```bash
scout -f domains.txt -l -s -i -tg -o results.txt
```

### Generate Report

```bash
scout -f domains.txt -s -i -p --html report.html
```

---

## Status Code Reference

| Code | Meaning           | Color  |
| ---- | ----------------- | ------ |
| 200  | OK                | Green  |
| 201  | Created           | Green  |
| 301  | Moved Permanently | Yellow |
| 302  | Found (Redirect)  | Yellow |
| 403  | Forbidden         | Red    |
| 404  | Not Found         | Red    |
| 500  | Server Error      | Red    |
| 0    | Connection Failed | Red    |

---

## Exit Codes

| Code | Meaning                                  |
| ---- | ---------------------------------------- |
| 0    | Success                                  |
| 1    | Error (file not found, no domains, etc.) |
| 130  | Interrupted by user (Ctrl+C)             |

---

[← Back to README](../README.md) | [← Usage Guide](USAGE.md) | [Telegram Setup →](TELEGRAM.md)
