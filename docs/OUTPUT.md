# Scout Output Formats

Guide to all output formats and their structure.

[← Back to README](../README.md) | [← Telegram Setup](TELEGRAM.md)

---

## Table of Contents

1. [Console Output](#console-output)
2. [Text Output](#text-output)
3. [CSV Output](#csv-output)
4. [JSON Output](#json-output)
5. [HTML Output](#html-output)
6. [Choosing the Right Format](#choosing-the-right-format)

---

## Console Output

Default output printed to terminal.

### Standard Mode

```bash
scout -f domains.txt
```

Output:

```
[200] https://example.com
[301] https://www.example.com
[✗] https://dead.example.com - DOWN
[403] https://private.example.com
```

### With Features

```bash
scout -f domains.txt -s -i -p --timing
```

Output:

```
[200] https://example.com | Server: nginx | IP: 93.184.216.34 | Title: Example Domain | Time: 0.23s
[301] https://www.example.com | Server: cloudflare | IP: 104.16.132.229 | Time: 0.15s | → https://example.com
```

### Live Only (`-l`)

```bash
scout -f domains.txt -l
```

Output (no DOWN entries):

```
[200] https://example.com
[301] https://www.example.com
[403] https://private.example.com
```

### Quiet Mode (`-q`)

```bash
scout -f domains.txt -l -q
```

Output (domains only):

```
https://example.com
https://www.example.com
https://private.example.com
```

### Color Coding

| Status          | Color  |
| --------------- | ------ |
| 2xx (Success)   | Green  |
| 3xx (Redirect)  | Yellow |
| 4xx/5xx (Error) | Red    |
| DOWN            | Red    |

Disable with `--no-color`.

---

## Text Output

Plain text file with live domains.

### Command

```bash
scout -f domains.txt -l -o results.txt
```

### File Content

```
https://example.com
https://www.example.com
https://api.example.com
https://app.example.com
```

### Use Cases

- Input for other tools
- Simple domain lists
- Pipeline integration

### Example Pipeline

```bash
scout -f domains.txt -l -o live.txt
cat live.txt | nuclei -t cves/
```

---

## CSV Output

Spreadsheet-compatible format with all data.

### Command

```bash
scout -f domains.txt -s -i -p -c results.csv
```

### File Content

```csv
domain,status_code,server,content_length,response_time,ip_address,title,redirect_url,technologies,ssl_info,timestamp
https://example.com,200,nginx,12345,0.234,93.184.216.34,"Example Domain",,,2026-02-02T10:30:00.123456
https://www.example.com,301,cloudflare,0,0.152,104.16.132.229,,https://example.com,,2026-02-02T10:30:00.456789
https://api.example.com,200,Apache,5678,0.189,93.184.216.35,"API Documentation",,PHP|Apache,2026-02-02T10:30:01.234567
```

### Columns

| Column         | Description                    |
| -------------- | ------------------------------ |
| domain         | Full URL                       |
| status_code    | HTTP status code               |
| server         | Web server name                |
| content_length | Response size in bytes         |
| response_time  | Time in seconds                |
| ip_address     | Resolved IP                    |
| title          | Page title                     |
| redirect_url   | Final URL after redirects      |
| technologies   | Detected tech (pipe-separated) |
| ssl_info       | SSL certificate hash           |
| timestamp      | Scan timestamp (ISO format)    |

### Use Cases

- Excel/Google Sheets analysis
- Data processing
- Reporting

### Open in Excel

```bash
scout -f domains.txt -s -i -c report.csv
start report.csv
```

---

## JSON Output

Structured data for programmatic use.

### Command

```bash
scout -f domains.txt -s -i -p --tech -j results.json
```

### File Structure

```json
{
	"scan_info": {
		"version": "1.0.0",
		"timestamp": "2026-02-02T10:30:00.123456",
		"total_domains": 100,
		"live_domains": 85
	},
	"results": [
		{
			"domain": "https://example.com",
			"status_code": 200,
			"server": "nginx",
			"content_length": 12345,
			"response_time": 0.234,
			"ip_address": "93.184.216.34",
			"title": "Example Domain",
			"redirect_url": null,
			"technologies": ["Nginx", "Bootstrap"],
			"ssl_info": "SHA256:a1b2c3d4e5f6",
			"timestamp": "2026-02-02T10:30:00.123456"
		},
		{
			"domain": "https://api.example.com",
			"status_code": 200,
			"server": "Apache",
			"content_length": 5678,
			"response_time": 0.189,
			"ip_address": "93.184.216.35",
			"title": "API Documentation",
			"redirect_url": null,
			"technologies": ["Apache", "PHP"],
			"ssl_info": null,
			"timestamp": "2026-02-02T10:30:01.234567"
		}
	]
}
```

### Use Cases

- API integration
- Custom processing scripts
- Data pipelines
- Elasticsearch ingestion

### Processing with jq

```bash
scout -f domains.txt -l -j results.json

cat results.json | jq '.results[].domain'

cat results.json | jq '.results[] | select(.status_code == 200)'

cat results.json | jq '.scan_info.live_domains'
```

### Python Processing

```python
import json

with open('results.json') as f:
    data = json.load(f)

for result in data['results']:
    if result['status_code'] == 200:
        print(f"{result['domain']} - {result['server']}")
```

---

## HTML Output

Visual report for presentations and sharing.

### Command

```bash
scout -f domains.txt -s -i -p --html report.html
```

### Features

- Dark theme design
- Summary statistics
- Color-coded status codes
- Clickable domain links
- Response time display
- Mobile responsive

### Preview

```
┌──────────────────────────────────────────────────────┐
│  🔍 Scout Scan Report                                │
├──────────────────────────────────────────────────────┤
│  ✅ Live: 85    ❌ Down: 15    📊 Total: 100        │
│  ⏰ 2026-02-02 10:30:00                              │
├──────────────────────────────────────────────────────┤
│  Domain          │ Status │ Server  │ IP          │  │
│  example.com     │  200   │ nginx   │ 93.184...   │  │
│  api.example.com │  200   │ Apache  │ 93.184...   │  │
│  www.example.com │  301   │ cloud.. │ 104.16...   │  │
└──────────────────────────────────────────────────────┘
```

### Use Cases

- Client reports
- Team presentations
- Documentation
- Visual analysis

### Open in Browser

```bash
scout -f domains.txt -s -i --html report.html
start report.html
```

---

## Choosing the Right Format

| Use Case         | Recommended Format |
| ---------------- | ------------------ |
| Pipeline input   | `-o` (text)        |
| Quick analysis   | `-q` (console)     |
| Spreadsheet work | `-c` (CSV)         |
| API/Scripts      | `-j` (JSON)        |
| Reports/Sharing  | `--html`           |
| Telegram         | `-tg` + any format |

### Combined Output

You can only use one file output at a time, but console always shows:

```bash
scout -f domains.txt -l -s -i -j results.json
```

This prints to console AND saves JSON.

### Multiple Formats

Run multiple times or convert JSON:

```bash
scout -f domains.txt -l -j results.json

python -c "import json; data=json.load(open('results.json')); print('\n'.join(r['domain'] for r in data['results']))" > results.txt
```

---

[← Back to README](../README.md) | [← Telegram Setup](TELEGRAM.md)
