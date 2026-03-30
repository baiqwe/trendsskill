# Google Trends Scanner Skill

## Overview

This skill provides automated Google Trends scanning capabilities for discovering rising search trends across 51 seed words. It includes validation tools, comprehensive documentation, and ready-to-use scripts.

## Quick Start

### Validate Keywords

```bash
# Run validation script
python3 skills/google-trends-scanner/scripts/validate_keywords.py
```

This will:
- Verify the 51 keywords match the configuration
- Display categorized keyword groups
- Show statistics and validation results

### Run Google Trends Scan

```bash
# Run complete scan with all 51 seed words
python3 niche_hunter_cli.py --once

# Expected runtime: ~1-2 hours
# Results saved to: data/niche_opportunities.json
```

## Skill Structure

```
skills/google-trends-scanner/
├── SKILL.md                    # Complete documentation
├── README.md                   # This file
└── scripts/
    └── validate_keywords.py   # Keyword validation tool
```

## Keywords

The scanner uses 51 seed words organized into 8 categories:

### 1. 工具与实用程序 (10)
Translator, Generator, Converter, Downloader, Uploader, Calculator, Builder, Compiler, Extractor, Viewer

### 2. 内容与结构 (6)
Example, Sample, Template, Format, Pattern, Scheme

### 3. 创建与编辑 (5)
Maker, Creator, Editor, Designer, Constructor

### 4. 分析与处理 (8)
Processor, Analyzer, Evaluator, Checker, Detector, Scraper, Comparator, Verifier

### 5. 通信与传输 (5)
Sender, Receiver, Interpreter, Syncer, Connector

### 6. 管理与监控 (8)
Manager, Monitor, Notifier, Tracker, Recorder, Planner, Scheduler, Optimizer

### 7. 探索与导航 (4)
Explorer, Navigator, Dashboard, Assistant

### 8. 系统与模拟 (3)
Simulator, Cataloger, Responder

## Usage Examples

### Basic Scan

```bash
python3 niche_hunter_cli.py --once
```

### Custom Configuration

```bash
python3 niche_hunter_cli.py --once --config custom_config.yaml
```

### View Results

```bash
# Latest results
cat data/niche_opportunities.json

# Scan progress
cat data/niche_scan_progress.json
```

### Analyze High-Growth Keywords

```bash
python3 -c "
import json
with open('data/niche_opportunities.json') as f:
    data = json.load(f)
    sorted_kw = sorted(data['opportunities'], key=lambda x: x['growth_rate'], reverse=True)
    for kw in sorted_kw[:20]:
        print(f\"{kw['growth_rate']:+}% - {kw['keyword']} (from {kw['seed_word']})\")
"
```

## Configuration

Edit `config.yaml` to customize:

```yaml
niche_hunter:
  delay_min: 60        # Minimum delay between requests (seconds)
  delay_max: 120       # Maximum delay between requests (seconds)
  seed_words:          # 51 seed words (see SKILL.md for full list)
    - Translator
    - Generator
    # ... (51 total)
```

## Features

- ✅ **51 Seed Words**: Comprehensive coverage of tool/utility keywords
- ✅ **Automatic Rate Limiting**: 60-120s delays with exponential backoff
- ✅ **Retry Logic**: Up to 20 retry attempts for reliability
- ✅ **Progress Tracking**: Real-time progress updates
- ✅ **Data Persistence**: Complete result storage
- ✅ **Validation Tools**: Built-in keyword validation

## Results

Each discovered keyword includes:

```json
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
```

## Recent Scan Results

**Latest Scan**: 2026-03-30
- **Keywords Discovered**: 532
- **Top Growth**: online casinos 2026 (63,500%)
- **Runtime**: ~1 hour 19 minutes

See `data/niche_opportunities.json` for complete results.

## Troubleshooting

### 429 Too Many Requests

Increase delays in config:
```yaml
niche_hunter:
  delay_min: 120
  delay_max: 240
```

### Timeout Errors

Check network connectivity. Scanner automatically retries up to 20 times.

### Empty Results

Some seed words may have no rising queries. This is normal behavior.

## Documentation

For complete documentation, see:
- **SKILL.md**: Full skill documentation with workflows and examples
- **config.yaml**: Configuration template
- **niche_hunter_cli.py**: Main CLI interface
- **src/niche_hunter.py**: Core scanning logic

## Best Practices

1. **Start with Safe Mode**: Use default delays (60-120s)
2. **Monitor Progress**: Check `niche_scan_progress.json` during scans
3. **Review Results**: Analyze results after each scan
4. **Customize Keywords**: Tailor seed words to your domain
5. **Backup Results**: Keep historical result files

## License

This skill is part of the trends project. See project LICENSE for details.
