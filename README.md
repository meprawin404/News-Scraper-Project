# News Scraper Project

A comprehensive web scraping project built with Scrapy to extract news articles from major Nepali news websites.

## Overview

This project scrapes news articles from three major Nepali news sources:
- **Ratopati** (english.ratopati.com)
- **Nepal Khabar** (en.nepalkhabar.com) 
- **Himalayan Times** (thehimalayantimes.com)

The scraped data includes article titles, content, publication dates, categories, and individual paragraphs in a structured JSON format.

## Project Structure

```
scrap_new/
├── README.md                    # Project documentation
├── requirements.txt             # Python dependencies
├── scrapy.cfg                   # Scrapy configuration
├── new/                         # Main Scrapy project
│   ├── __init__.py
│   ├── items.py                 # Data structure definitions
│   ├── middlewares.py           # Custom middlewares
│   ├── pipelines.py             # Data processing pipelines
│   ├── settings.py              # Scrapy settings
│   └── spiders/                 # Spider implementations
│       ├── __init__.py
│       ├── ratopati.py          # Ratopati news spider
│       ├── nepalkhabar.py       # Nepal Khabar spider
│       └── himalayan.py         # Himalayan Times spider
└── output/                      # Generated data files (created after running)
    ├── ratopati.json
    ├── nepalkhabar.json
    └── himalayan.json
```

## Features

### Data Extraction
- **Article Title**: Main headline of the news article
- **Content**: Full article text content
- **Publication Date**: Formatted as YYYY-MM-DD
- **Category**: News category (politics, sports, health, etc.)
- **Individual Paragraphs**: First three paragraphs separately
- **URL**: Source article URL

### Spider Capabilities
- **Pagination Support**: Automatically follows pagination links
- **Rate Limiting**: Respectful crawling with configurable delays
- **Error Handling**: Robust error handling and logging
- **Date Normalization**: Converts various date formats to ISO format
- **Duplicate Detection**: Built-in duplicate filtering

## Installation

### Prerequisites
- Python 3.7+
- pip package manager

### Setup

1. **Clone or download the project**
   ```bash
   cd /path/to/scrap_new
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On macOS/Linux
   # or
   .venv\Scripts\activate     # On Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Basic Commands

Run individual spiders:

```bash
# Scrape Ratopati news
scrapy crawl ratopati -o ratopati.json

# Scrape Nepal Khabar news  
scrapy crawl nepalkhabar -o nepalkhabar.json

# Scrape Himalayan Times news
scrapy crawl himalayan -o himalayan.json
```

### Advanced Usage

**Limit number of articles:**
```bash
scrapy crawl ratopati -s CLOSESPIDER_ITEMCOUNT=100 -o ratopati_100.json
```

**Set time limit (in seconds):**
```bash
scrapy crawl nepalkhabar -s CLOSESPIDER_TIMEOUT=600 -o nepalkhabar_10min.json
```

**Adjust crawling speed:**
```bash
scrapy crawl himalayan -s DOWNLOAD_DELAY=3 -o himalayan_slow.json
```

**Run with verbose logging:**
```bash
scrapy crawl ratopati -L INFO -o ratopati.json
```

### Combined Commands

**Test run with limits:**
```bash
scrapy crawl ratopati -s CLOSESPIDER_ITEMCOUNT=50 -s DOWNLOAD_DELAY=2 -L INFO -o test_ratopati.json
```

## Configuration

### Spider Settings

Each spider has configurable settings in their `custom_settings`:

```python
custom_settings = {
    "USER_AGENT": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)...",
    "ROBOTSTXT_OBEY": False,
    "DOWNLOAD_DELAY": 1,              # Delay between requests (seconds)
    "CLOSESPIDER_ITEMCOUNT": 1000,    # Stop after N items
    "CONCURRENT_REQUESTS": 1,         # Number of concurrent requests
}
```

### Common Settings

| Setting | Description | Default |
|---------|-------------|---------|
| `DOWNLOAD_DELAY` | Delay between requests | 1 second |
| `CLOSESPIDER_ITEMCOUNT` | Max articles to scrape | No limit |
| `CLOSESPIDER_TIMEOUT` | Max time to run (seconds) | No limit |
| `CONCURRENT_REQUESTS` | Concurrent requests | 1 |

## Output Format

The scraped data is saved in JSON format with the following structure:

```json
{
  "category": "politics",
  "title": "Example News Article Title", 
  "content": "Full article content...",
  "date": "2025-08-01",
  "paragraph_1": "First paragraph text...",
  "paragraph_2": "Second paragraph text...", 
  "paragraph_3": "Third paragraph text...",
  "url": "https://example.com/news/article"
}
```

## Spider Details

### Ratopati Spider
- **Categories**: Politics, Society, Health, Business, Sports, International, Diplomacy, Science & Technology
- **Date Format**: Extracts from author info section
- **Pagination**: Uses numbered pagination

### Nepal Khabar Spider  
- **Categories**: Politics, Society, Business, Sports, Entertainment, Opinion, Lifestyle, Blog
- **Date Format**: Extracts from meta information with time
- **Pagination**: UK-pagination style navigation

### Himalayan Times Spider
- **Categories**: Kathmandu, World, Opinion, Business, Sports, Entertainment, Lifestyle, Science & Tech, Health
- **Date Format**: Extracts from article_date div
- **Pagination**: Rel="next" attribute navigation

## Data Processing

### Date Normalization
All spiders normalize dates to `YYYY-MM-DD` format:

- **Input**: `"July 30, 2025"` or `"03:17 pm Aug 01, 2025"`
- **Output**: `"2025-07-30"` or `"2025-08-01"`

### Content Cleaning
- Removes extra whitespace and newlines
- Joins multiple text nodes into coherent content
- Handles both direct text and nested HTML elements

## Troubleshooting

### Common Issues

**1. Spider not finding articles:**
```bash
# Check if the website structure changed
scrapy shell "https://english.ratopati.com/category/politics"
```

**2. Date parsing errors:**
```bash
# Check logs for date format warnings
scrapy crawl ratopati -L WARNING
```

**3. Rate limiting/blocking:**
```bash
# Increase delay between requests
scrapy crawl ratopati -s DOWNLOAD_DELAY=5
```

### Debugging Commands

**Test individual URLs:**
```bash
scrapy shell "https://thehimalayantimes.com/some-article"
```

**Check spider syntax:**
```bash
scrapy check ratopati
```

**View available spiders:**
```bash
scrapy list
```

## Performance Tips

1. **For testing**: Use `CLOSESPIDER_ITEMCOUNT=10-50`
2. **For production**: Set appropriate `DOWNLOAD_DELAY` (1-3 seconds)
3. **For large datasets**: Use `CONCURRENT_REQUESTS=1` to be respectful
4. **Monitor progress**: Use `-L INFO` for detailed logging

## Dependencies

Key dependencies from `requirements.txt`:

- **Scrapy 2.13.3**: Web scraping framework
- **lxml 6.0.0**: XML/HTML parsing
- **requests 2.32.4**: HTTP library  
- **Twisted 25.5.0**: Asynchronous networking
- **cssselect 1.3.0**: CSS selector engine

## Legal and Ethical Considerations

- **Respect robots.txt**: Currently disabled for scraping purposes
- **Rate limiting**: Built-in delays to prevent server overload
- **Fair usage**: Designed for research and analysis purposes
- **Data rights**: Ensure compliance with website terms of service

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test with sample runs
5. Submit a pull request

## License

This project is for educational and research purposes. Please respect the terms of service of the scraped websites.

## Contact

For questions or issues, please check the logs first and ensure all dependencies are properly installed.

---

**Last Updated**: August 2025  
**Scrapy Version**: 2.13.3  
**Python Version**: 3.12+
