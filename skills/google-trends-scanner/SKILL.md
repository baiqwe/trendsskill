---
name: google-trends-scanner
description: Google Trends keyword scanner for discovering rising search trends. Use this when you need to analyze search trends, find emerging keywords, or monitor keyword growth rates across multiple seed words. Ideal for market research, SEO analysis, content strategy, and product development.
---

# Google Trends Scanner

## Overview

This skill enables automated Google Trends scanning to discover rising keywords and search trends across multiple seed words. It provides comprehensive trend analysis with growth rates, keyword categorization, and actionable insights for market research and content strategy.

## Quick Start

### Basic Scan

```bash
# Run a complete scan with all 51 seed words
python3 niche_hunter_cli.py --once

# Run with custom config
python3 niche_hunter_cli.py --once --config custom_config.yaml
```

### View Results

```bash
# View latest results
cat data/niche_opportunities.json

# View scan progress
cat data/niche_scan_progress.json
```

## Core Capabilities

### 1. Multi-Seed Word Scanning

Scans 51 pre-configured seed words to discover related rising keywords:

**Tool & Utility Words:**
- Translator, Generator, Example, Convert, Online, Downloader, Maker, Creator, Editor, Processor
- Designer, Compiler, Analyzer, Evaluator, Sender, Receiver, Interpreter, Uploader, Calculator

**Content & Structure Words:**
- Sample, Template, Format, Builder, Scheme, Pattern, Checker, Detector, Scraper, Manager
- Explorer, Dashboard, Planner, Tracker, Recorder, Optimizer, Scheduler, Converter, Viewer

**System & Monitoring Words:**
- Extractor, Monitor, Notifier, Verifier, Simulator, Assistant, Constructor, Comparator
- Navigator, Syncer, Connector, Cataloger, Responder

### 2. Rising Keyword Detection

Automatically detects keywords with significant growth rates:
- **Rising Queries**: Keywords with exponential growth (e.g., +400%, +1500%)
- **Top Queries**: High-volume search terms
- **Growth Rate Analysis**: Quantifies trend momentum

### 3. Smart Rate Limiting

Built-in protection against Google Trends API limits:
- **Configurable Delays**: 60-120 seconds between requests
- **Automatic Retries**: Up to 20 retry attempts with exponential backoff
- **429 Error Handling**: Graceful handling of rate limits
- **Timeout Management**: 30-60 second timeouts for reliability

### 4. Data Persistence

Comprehensive data storage and tracking:
- **Real-time Progress**: `data/niche_scan_progress.json`
- **Complete Results**: `data/niche_opportunities.json`
- **Historical Data**: Timestamped result files
- **Raw Data Mode**: Unfiltered keyword collection

## Workflow

### Step 1: Configuration

Edit `config.yaml` to customize scanning parameters:

```yaml
niche_hunter:
  delay_min: 60        # Minimum delay between requests (seconds)
  delay_max: 120       # Maximum delay between requests (seconds)
  seed_words:          # List of seed words to scan
    - Translator
    - Generator
    # ... (51 total seed words)
```

### Step 2: Run Scan

Execute the scanner:

```bash
python3 niche_hunter_cli.py --once
```

**Expected Runtime:** ~1-2 hours for 51 seed words

**Progress Tracking:**
- Real-time progress saved to `data/niche_scan_progress.json`
- Intermediate results saved after each seed word
- Automatic resume on interruption

### Step 3: Analyze Results

Results include:

```json
{
  "opportunities": [
    {
      "keyword": "home generator installation near me",
      "seed_word": "Generator",
      "growth_rate": 400,
      "tool_score": 0,
      "intent": "",
      "mvp_idea": "",
      "discovered_at": "2026-03-30T15:27:59.717376",
      "status": "🆕 待看",
      "raw_data": true
    }
  ],
  "last_updated": "2026-03-30T16:45:30.359409"
}
```

**Key Fields:**
- `keyword`: The discovered rising keyword
- `seed_word`: Original seed word that generated this result
- `growth_rate`: Percentage growth (e.g., 400 = +400%)
- `discovered_at`: Timestamp of discovery
- `status`: Current status (🆕 待看 = New/Pending Review)

### Step 4: Filter & Prioritize

Sort results by growth rate:

```bash
# Extract top 20 keywords by growth rate
python3 -c "
import json
with open('data/niche_opportunities.json') as f:
    data = json.load(f)
    sorted_kw = sorted(data['opportunities'], key=lambda x: x['growth_rate'], reverse=True)
    for kw in sorted_kw[:20]:
        print(f\"{kw['growth_rate']:+}% - {kw['keyword']} (from {kw['seed_word']})\")
"
```

## Advanced Usage

### Custom Seed Words

Create a custom configuration:

```yaml
# custom_config.yaml
niche_hunter:
  seed_words:
    - AI
    - Machine Learning
    - Blockchain
    - Cryptocurrency
  delay_min: 30
  delay_max: 60
```

Run with custom config:

```bash
python3 niche_hunter_cli.py --once --config custom_config.yaml
```

### Scheduled Scanning

Set up automated scanning:

```bash
# Run every 6 hours
python3 niche_hunter_cli.py  # (without --once flag)
```

### Integration with Web Interface

The scanner integrates with the web dashboard:
- Results automatically available in `data/niche_opportunities.json`
- Progress tracking via `data/niche_scan_progress.json`
- Real-time updates during scanning

## Performance Optimization

### Speed vs. Reliability

**Fast Mode** (higher risk of rate limits):
```yaml
niche_hunter:
  delay_min: 10
  delay_max: 20
```

**Safe Mode** (recommended):
```yaml
niche_hunter:
  delay_min: 60
  delay_max: 120
```

**Ultra-Safe Mode** (for critical scans):
```yaml
niche_hunter:
  delay_min: 120
  delay_max: 240
```

### Resume Interrupted Scans

The scanner automatically resumes from the last completed seed word. No manual intervention needed.

## Troubleshooting

### Common Issues

**Issue**: 429 Too Many Requests errors
- **Solution**: Increase `delay_min` and `delay_max` in config
- **Scanner automatically retries** with exponential backoff

**Issue**: Timeout errors
- **Solution**: Check network connectivity
- **Scanner retries up to 20 times** with increasing delays

**Issue**: Empty results
- **Solution**: Verify seed words are valid
- **Some seed words may have no rising queries**

### Debug Mode

Enable detailed logging:

```yaml
logging:
  level: DEBUG
  file: ./logs/niche_hunter_debug.log
```

## Data Analysis Examples

### Find High-Growth Keywords

```python
import json

with open('data/niche_opportunities.json') as f:
    data = json.load(f)

# Filter keywords with >1000% growth
high_growth = [kw for kw in data['opportunities'] if kw['growth_rate'] > 1000]

print(f"Found {len(high_growth)} high-growth keywords:")
for kw in sorted(high_growth, key=lambda x: x['growth_rate'], reverse=True)[:10]:
    print(f"  {kw['growth_rate']:+}% - {kw['keyword']}")
```

### Analyze by Seed Word

```python
import json
from collections import defaultdict

with open('data/niche_opportunities.json') as f:
    data = json.load(f)

# Group by seed word
by_seed = defaultdict(list)
for kw in data['opportunities']:
    by_seed[kw['seed_word']].append(kw)

# Print summary
for seed, keywords in sorted(by_seed.items(), key=lambda x: len(x[1]), reverse=True):
    avg_growth = sum(k['growth_rate'] for k in keywords) / len(keywords)
    print(f"{seed}: {len(keywords)} keywords, avg growth: {avg_growth:.1f}%")
```

## Best Practices

1. **Start with Safe Mode**: Use default delays (60-120s) for initial scans
2. **Monitor Progress**: Check `niche_scan_progress.json` during long scans
3. **Review Results Regularly**: Analyze results after each scan
4. **Customize Seed Words**: Tailor seed words to your domain
5. **Backup Results**: Keep historical result files for trend analysis
6. **Handle Rate Limits**: Let the scanner handle 429 errors automatically

## Resources

### scripts/

**validate_keywords.py**
Keyword validation tool
- Verifies 51 keywords match configuration
- Displays categorized keyword groups
- Shows statistics and validation results

**niche_hunter_cli.py**
Main CLI interface for Google Trends scanning
- Supports single-run and scheduled modes
- Configurable via command-line arguments
- Automatic progress tracking and resume

**src/niche_hunter.py**
Core scanning logic
- Multi-seed word processing
- Rate limiting and retry logic
- Data persistence and export

### references/

**config.yaml**
Configuration template with all available options
- Seed word list
- Delay settings
- API configuration
- Logging options

**data/niche_opportunities.json**
Latest scan results
- Complete keyword list
- Growth rates and metadata
- Discovery timestamps

**data/niche_scan_progress.json**
Real-time scan progress
- Current/total seed words
- Status messages
- Progress percentage

---

**Note**: This scanner uses the pytrends library to access Google Trends data. Always respect Google's rate limits and terms of service.
