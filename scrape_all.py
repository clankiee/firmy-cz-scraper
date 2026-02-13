#!/usr/bin/env python3
import requests
from bs4 import BeautifulSoup
import csv
import re
import time
import sys

sys.stdout = sys.stderr = open(sys.stdout.fileno(), mode='w', buffering=1)

# Load all URLs
with open('/tmp/all_motokary_urls.txt') as f:
    URLS = [line.strip() for line in f if line.strip()]

def extract_phone(text):
    if not text:
        return ''
    cleaned = re.sub(r'[\s\-\(\)]', '', text)
    patterns = [r'\+420\d{9}', r'00420\d{9}', r'(?<!\d)\d{9}(?!\d)']
    for pattern in patterns:
        m = re.findall(pattern, cleaned)
        if m:
            phone = m[0]
            if phone.startswith('+420'):
                return f"+420 {phone[4:7]} {phone[7:10]} {phone[10:]}"
            elif phone.startswith('00420'):
                return f"+420 {phone[5:8]} {phone[8:11]} {phone[11:]}"
            elif len(phone) == 9:
                return f"+420 {phone[:3]} {phone[3:6]} {phone[6:]}"
    return ''

def scrape(url):
    try:
        print(f"[{url.split('/')[-1][:45]}]", flush=True)
        resp = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=8)
        soup = BeautifulSoup(resp.text, 'html.parser')
        
        company = {
            'Company Name': soup.find('title').text.split('•')[0].strip() if soup.find('title') else '',
            'Email': '',
            'Phone': '',
            'Contact Person': '',
            'Website': '',
            'Industry': 'Motokáry / Go-kart Racing',
            'Source': 'Website',
            'Status': 'Not Contacted',
            'Notes': ''
        }
        
        # Email
        mailto = soup.find('a', href=re.compile(r'^mailto:'))
        if mailto:
            company['Email'] = mailto.get('href').replace('mailto:', '').split('?')[0]
        
        # Phone  
        tel = soup.find('a', href=re.compile(r'^tel:'))
        if tel:
            company['Phone'] = extract_phone(tel.get('href').replace('tel:', ''))
        
        # Website
        for link in soup.find_all('a', href=True):
            href = link.get('href', '')
            if href.startswith('http') and not any(x in href for x in ['firmy.cz', 'seznam', 'mapy', 'facebook', 'instagram']):
                company['Website'] = href
                break
        
        print(f"  ✓ {company['Company Name'][:45]}", flush=True)
        if company['Email']:
            print(f"    ✉️  {company['Email']}", flush=True)
        if company['Phone']:
            print(f"    📞 {company['Phone']}", flush=True)
        
        # If have website and missing phone, try scraping it
        if company['Website'] and not company['Phone']:
            try:
                r = requests.get(company['Website'], timeout=5)
                s = BeautifulSoup(r.text, 'html.parser')
                t = s.find('a', href=re.compile(r'^tel:'))
                if t:
                    company['Phone'] = extract_phone(t.get('href').replace('tel:', ''))
                    print(f"    📞 {company['Phone']} (web)", flush=True)
                else:
                    p = extract_phone(s.get_text())
                    if p:
                        company['Phone'] = p
                        print(f"    📞 {p} (web)", flush=True)
            except:
                pass
        
        return company
    except Exception as e:
        print(f"  ✗ {str(e)[:50]}", flush=True)
        return None

print(f"=== Scraping {len(URLS)} Motokáry Companies ===\n", flush=True)

companies = []
for i, url in enumerate(URLS, 1):
    print(f"[{i}/{len(URLS)}] ", end='', flush=True)
    c = scrape(url)
    if c and c['Company Name']:
        companies.append(c)
    time.sleep(1.2)
    print(flush=True)

output = '/root/.openclaw/workspace/scraper/motokary_ALL_leads.csv'
with open(output, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['Company Name', 'Email', 'Phone', 'Contact Person', 'Website', 'Industry', 'Source', 'Status', 'Notes'])
    w.writeheader()
    w.writerows(companies)

emails = sum(1 for c in companies if c['Email'])
phones = sum(1 for c in companies if c['Phone'])

print(f"\n✅ COMPLETE! {len(companies)} companies scraped", flush=True)
print(f"💾 {output}", flush=True)
print(f"📧 Emails: {emails}/{len(companies)} ({emails*100//len(companies) if companies else 0}%)", flush=True)
print(f"📞 Phones: {phones}/{len(companies)} ({phones*100//len(companies) if companies else 0}%)", flush=True)
