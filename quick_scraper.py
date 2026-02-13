#!/usr/bin/env python3
"""
Quick Firmy.cz Scraper - Scrapes specific company URLs
"""

import requests
from bs4 import BeautifulSoup
import csv
import re
import time

# Company URLs to scrape
COMPANY_URLS = [
    "https://www.firmy.cz/detail/12970942-caravan-metropol-karting-praha-trebonice.html",
    "https://www.firmy.cz/detail/584983-pujcovna-pujami-motokary-ctyrkolky-motokros-rychnov-nad-kneznou.html",
    "https://www.firmy.cz/detail/13157795-rz1-racing-shop-praha-stresovice.html",
    "https://www.firmy.cz/detail/167686-automotodrom-brno-ostrovacice.html",
    "https://www.firmy.cz/detail/741930-kart-arena-litomysl-litomysl-mesto.html",
    "https://www.firmy.cz/detail/13013188-kartplanet-praha-hrdlorezy.html",
    "https://www.firmy.cz/detail/413583-pujcovna-motokar-albrechticky-albrechticky.html",
    "https://www.firmy.cz/detail/13211332-motokary-stare-mesto-stare-mesto.html",
    "https://www.firmy.cz/detail/13646060-motokary-horovice-horovice.html",
    "https://www.firmy.cz/detail/178406-motobydlo-motokarova-draha-hronov-velky-drevic.html",
    "https://www.firmy.cz/detail/12969127-koreny-racing-olomouc.html",
    "https://www.firmy.cz/detail/13162792-motokary-kutna-hora-kutna-hora-karlov.html",
    "https://www.firmy.cz/detail/12954159-jiri-kysela-motokary-liberec-iv-perstyn.html",
    "https://www.firmy.cz/detail/2111996-autoklub-hradiste-v-acr-pisek-prazske-predmesti.html",
]

def extract_email(text):
    """Extract email from text"""
    if not text:
        return ''
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    matches = re.findall(email_pattern, text)
    valid_emails = [m for m in matches if not any(x in m.lower() for x in ['example', 'domain', 'email', 'sentry'])]
    return valid_emails[0] if valid_emails else ''

def extract_phone(text):
    """Extract Czech phone number"""
    if not text:
        return ''
    # Clean up text
    cleaned = text.replace(' ', '').replace('-', '').replace('(', '').replace(')', '')
    
    # Find phone numbers
    patterns = [
        r'\+420\d{9}',
        r'00420\d{9}',
        r'(?<!\d)\d{9}(?!\d)',  # 9 digits not part of longer number
    ]
    
    for pattern in patterns:
        matches = re.findall(pattern, cleaned)
        if matches:
            phone = matches[0]
            # Format nicely
            if phone.startswith('+420'):
                return f"+420 {phone[4:7]} {phone[7:10]} {phone[10:]}"
            elif phone.startswith('00420'):
                return f"+420 {phone[5:8]} {phone[8:11]} {phone[11:]}"
            elif len(phone) == 9:
                return f"+420 {phone[:3]} {phone[3:6]} {phone[6:]}"
    return ''

def scrape_company(url):
    """Scrape company details"""
    try:
        print(f"Scraping: {url.split('/')[-1][:60]}")
        
        resp = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=15)
        if resp.status_code != 200:
            print(f"  ✗ Status {resp.status_code}")
            return None
        
        soup = BeautifulSoup(resp.text, 'html.parser')
        
        company = {
            'Company Name': '',
            'Email': '',
            'Phone': '',
            'Contact Person': '',
            'Website': '',
            'Industry': 'Motokáry / Go-kart Racing',
            'Source': 'Website',
            'Status': 'Not Contacted',
            'Notes': ''
        }
        
        # Company name
        title_tag = soup.find('title')
        if title_tag:
            name = title_tag.text.split('•')[0].split('|')[0].strip()
            company['Company Name'] = name
        
        if not company['Company Name']:
            h1 = soup.find('h1')
            if h1:
                company['Company Name'] = h1.text.strip()
        
        # Phone - look for tel: links first
        tel_links = soup.find_all('a', href=re.compile(r'^tel:'))
        if tel_links:
            phone_text = tel_links[0].get('href').replace('tel:', '').replace('tel%3A', '')
            company['Phone'] = extract_phone(phone_text)
        
        # Email - look for mailto: links
        mailto_links = soup.find_all('a', href=re.compile(r'^mailto:'))
        if mailto_links:
            email = mailto_links[0].get('href').replace('mailto:', '').split('?')[0]
            if '@' in email:
                company['Email'] = email
        
        # If no email from mailto, search page text
        if not company['Email']:
            page_text = soup.get_text()
            company['Email'] = extract_email(page_text)
        
        # Website - find external links
        for link in soup.find_all('a', href=True):
            href = link.get('href', '')
            if href.startswith('http') and 'firmy.cz' not in href and 'seznam.cz' not in href:
                if not any(x in href.lower() for x in ['facebook', 'instagram', 'twitter', 'mailto']):
                    company['Website'] = href
                    break
        
        # Output
        print(f"  ✓ {company['Company Name'][:50]}")
        if company['Phone']:
            print(f"    📞 {company['Phone']}")
        if company['Email']:
            print(f"    ✉️  {company['Email']}")
        if company['Website']:
            print(f"    🌐 {company['Website'][:60]}")
        
        return company
        
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return None

def main():
    print(f"=== Scraping {len(COMPANY_URLS)} Motokáry Companies ===\n")
    
    companies = []
    for i, url in enumerate(COMPANY_URLS, 1):
        print(f"[{i}/{len(COMPANY_URLS)}] ", end='')
        company = scrape_company(url)
        if company and company['Company Name']:
            companies.append(company)
        time.sleep(1)  # Be polite
        print()
    
    # Export to CSV
    if companies:
        output_file = '/root/.openclaw/workspace/scraper/motokary_leads.csv'
        fieldnames = ['Company Name', 'Email', 'Phone', 'Contact Person', 'Website', 'Industry', 'Source', 'Status', 'Notes']
        
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(companies)
        
        print(f"\n✅ SUCCESS!")
        print(f"📄 Scraped {len(companies)} companies")
        print(f"💾 Saved to: {output_file}")
        
        # Stats
        with_email = sum(1 for c in companies if c['Email'])
        with_phone = sum(1 for c in companies if c['Phone'])
        with_website = sum(1 for c in companies if c['Website'])
        
        print(f"\n📊 Contact Info:")
        print(f"  • With email: {with_email}/{len(companies)}")
        print(f"  • With phone: {with_phone}/{len(companies)}")
        print(f"  • With website: {with_website}/{len(companies)}")
    else:
        print("\n❌ No data extracted")

if __name__ == '__main__':
    main()
