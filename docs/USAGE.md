# Scout Usage Guide

Complete guide for using Scout effectively.

[← Back to README](../README.md) | [Flags Reference →](FLAGS.md)

---

## Table of Contents

1. [Basic Scanning](#basic-scanning)
2. [Input Methods](#input-methods)
3. [Output Options](#output-options)
4. [Feature Combinations](#feature-combinations)
5. [Pipeline Integration](#pipeline-integration)
6. [Performance Tuning](#performance-tuning)
7. [Real-World Workflows](#real-world-workflows)

---

## Basic Scanning

### Scan a Single Domain

```bash
python scout.py -d example.com
```

### Scan from File

```bash
python scout.py -f domains.txt
```

### Show Only Live Domains

```bash
python scout.py -f domains.txt -l
```

### Verbose Output

```bash
python scout.py -f domains.txt -v
```

---

## Input Methods

### 1. File Input (`-f`)

Create a text file with one domain per line:

```
example.com
sub.example.com
api.example.com
```

Then scan:

```bash
python scout.py -f domains.txt -l
```

### 2. Single Domain (`-d`)

```bash
python scout.py -d https://example.com -v -s
```

### 3. Standard Input (Pipe)

```bash
cat domains.txt | python scout.py -l
```

```bash
echo "example.com" | python scout.py
```

```bash
subfinder -d example.com | python scout.py -l
```

---

## Output Options

### Text Output (`-o`)

Saves list of live domains:

```bash
python scout.py -f domains.txt -l -o results.txt
```

### CSV Output (`-c`)

Full data in spreadsheet format:

```bash
python scout.py -f domains.txt -s -i -c results.csv
```

### JSON Output (`-j`)

Structured data for programmatic use:

```bash
python scout.py -f domains.txt -s -i -p -j results.json
```

### HTML Report (`--html`)

Beautiful visual report:

```bash
python scout.py -f domains.txt -s -i -p --html report.html
```

---

## Feature Combinations

### Reconnaissance Scan

Get server, IP, and title:

```bash
python scout.py -f domains.txt -l -s -i -p
```

### Full Analysis

All features enabled:

```bash
python scout.py -f domains.txt -s -i -p --tech --ssl --timing -v
```

### Fast Scan

Live domains only, minimal output:

```bash
python scout.py -f domains.txt -l -q -t 100
```

### Filter by Status

Only 200 OK responses:

```bash
python scout.py -f domains.txt --status-codes 200
```

Exclude 404 and 500:

```bash
python scout.py -f domains.txt --exclude-codes 404,500
```

### Follow Redirects

```bash
python scout.py -f domains.txt -l -F
```

---

## Pipeline Integration

### With Subfinder

```bash
subfinder -d example.com -silent | python scout.py -l -o live.txt
```

### With Amass

```bash
amass enum -d example.com | python scout.py -l -tg
```

### With Nuclei

```bash
python scout.py -f domains.txt -l -q | nuclei -t cves/
```

### With httpx

```bash
cat domains.txt | python scout.py -l -q | httpx -silent -title
```

### Chain Multiple Tools

```bash
subfinder -d target.com | python scout.py -l -q | nuclei -t exposures/ | notify
```

---

## Performance Tuning

### Increase Threads

Default is 30. For fast networks:

```bash
python scout.py -f domains.txt -t 100 -l
```

### Adjust Timeout

Default is 10 seconds. For slow targets:

```bash
python scout.py -f domains.txt -T 20 -l
```

For fast scanning:

```bash
python scout.py -f domains.txt -T 5 -l
```

### Retry Failed Requests

Default is 2 retries:

```bash
python scout.py -f domains.txt -r 3 -l
```

### Optimal Settings for Large Scans

```bash
python scout.py -f large_list.txt -t 50 -T 8 -r 1 -l -q
```

---

## Real-World Workflows

### Bug Bounty Recon

```bash
subfinder -d target.com -silent | python scout.py -l -s -i -tg -o live_subdomains.txt
```

### Asset Inventory

```bash
python scout.py -f company_domains.txt -s -i -p --tech -j inventory.json
```

### Monitoring Script

```bash
python scout.py -f critical_assets.txt -l --tg-summary -o status.txt
```

### Generate Client Report

```bash
python scout.py -f scope.txt -s -i -p --html client_report.html
```

### CI/CD Integration

```bash
python scout.py -f endpoints.txt -l -q --status-codes 200 || exit 1
```

---

## Tips

1. **Start with `-l`** to only see live domains
2. **Use `-q`** for clean output in pipelines
3. **Add `-v`** when debugging issues
4. **Use `-t 100`** for large scans on good networks
5. **Export to JSON** for further processing
6. **Enable Telegram** for long-running scans

---

[← Back to README](../README.md) | [Flags Reference →](FLAGS.md)
