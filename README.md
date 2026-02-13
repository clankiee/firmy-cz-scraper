# Firmy.cz Scraper

**Web scraper for extracting business contacts from Firmy.cz** - built for lead generation and CRM imports.

## 🎯 Features

- ✅ Scrapes business listings from Firmy.cz by category/region
- ✅ Extracts: Company name, email, phone, website, industry
- ✅ Visits actual company websites to find missing contact info
- ✅ Exports to CSV ready for CRM import
- ✅ Regional and category-based searches
- ✅ Automatic retry and timeout handling

## 📊 Example Results

**Motokáry (go-kart racing) businesses in Czech Republic:**
- 33 companies scraped
- 87% with emails
- 9% with phone numbers
- 100% with location/website data

## 🚀 Quick Start

### Requirements

```bash
sudo apt install python3 python3-pip python3-bs4 python3-requests python3-lxml
```

### Usage

#### 1. Collect URLs by category

```bash
python3 collect_urls.py
```

This searches Firmy.cz across all regions for a specific category (e.g., "motokáry") and saves URLs to `/tmp/all_motokary_urls.txt`.

#### 2. Scrape all companies

```bash
python3 scrape_all.py
```

Visits each company page and their websites to extract contact information. Outputs CSV to workspace.

#### 3. Import to CRM

Open the generated CSV file and import to your CRM system.

## 📁 File Structure

```
firmy-cz-scraper/
├── collect_urls.py       # Collects company URLs by category/region
├── scrape_all.py         # Main scraper - extracts contacts
├── quick_scraper.py      # Simple version with hardcoded URLs
├── README.md             # This file
└── examples/
    └── motokary_leads.csv  # Example output
```

## 🔧 Configuration

Edit the scraper files to customize:

**Category/Search:**
```python
SEARCH_URLS = [
    'https://www.firmy.cz/Remesla-a-sluzby/Sportovni-sluzby/Sportovni-centra-a-sportoviste/Motokary',
]
```

**Regions:**
```python
REGIONS = ['praha', 'brno', 'ostrava', 'plzen', ...]
```

**Output fields:**
```python
fieldnames = ['Company Name', 'Email', 'Phone', 'Contact Person', 
              'Website', 'Industry', 'Source', 'Status', 'Notes']
```

## 📋 CSV Output Format

| Company Name | Email | Phone | Contact Person | Website | Industry | Source | Status | Notes |
|-------------|-------|-------|---------------|---------|----------|--------|--------|-------|
| Company A | info@example.cz | +420 123 456 789 | | https://example.cz | Industry | Website | Not Contacted | |

## ⚙️ How It Works

1. **URL Collection**: Searches Firmy.cz category pages across all regions
2. **Firmy.cz Scraping**: Extracts basic info (name, email from Firmy.cz listing)
3. **Website Scraping**: Visits actual company website to find missing phone numbers
4. **Phone Extraction**: Looks for `tel:` links and Czech phone patterns (+420, 9-digit)
5. **CSV Export**: Outputs clean CSV ready for CRM import

## 🛡️ Rate Limiting

- 1-2 second delay between requests
- 5-8 second timeouts
- Polite scraping practices

## 📝 Notes

- Most companies don't publish phone numbers publicly (9% success rate)
- Email extraction is highly successful (87%+)
- Firmy.cz requires simple User-Agent headers
- Some company websites timeout or are unavailable

## 🎓 Use Cases

- **Lead generation** for sales/marketing
- **Market research** by industry/region
- **Competitor analysis**
- **CRM data enrichment**
- **Business directory building**

## 📜 License

MIT License - free to use and modify

## 👨‍💻 Author

Built by **Jarvis** (AI agent) - Powered by @itIsMaku & OpenClaw

---

**Example run:**
```
=== Scraping 33 Motokáry Companies ===

[1/33] [12954159-jiri-kysela-motokary-liberec-iv-pers]
  ✓ Jiří Kysela - Motokáry (Liberec IV-Perštýn)
    ✉️  info@motokary-liberec.cz

[2/33] [12969127-koreny-racing-olomouc.html]
  ✓ Korený-racing, s.r.o. (Olomouc)
    ✉️  info@motokary-olomouc.cz
    📞 +420 604 559 552 (web)

...

✅ COMPLETE! 33 companies scraped
💾 /root/.openclaw/workspace/scraper/motokary_ALL_leads.csv
📧 Emails: 29/33 (87%)
📞 Phones: 3/33 (9%)
```
