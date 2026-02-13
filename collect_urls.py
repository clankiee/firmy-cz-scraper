#!/usr/bin/env python3
"""
Collect all motokáry URLs from Firmy.cz
"""

import requests
from bs4 import BeautifulSoup
import time

# Try different category URLs and search patterns
SEARCH_URLS = [
    'https://www.firmy.cz/Remesla-a-sluzby/Sportovni-sluzby/Sportovni-centra-a-sportoviste/Motokary',
    'https://en.firmy.cz/Trades-and-services/Sports-services/Sport-centers-and-facilities/Kart-racing',
]

# Also try regional searches
REGIONS = [
    'praha', 'brno', 'ostrava', 'plzen', 'liberec', 'olomouc', 'zlin', 
    'ceske-budejovice', 'hradec-kralove', 'pardubice', 'usti-nad-labem',
    'kraj-stredocesky', 'kraj-jihomoravsky', 'kraj-moravskoslezsky',
]

all_urls = set()

print("Collecting all motokáry company URLs...\n")

# Try main category
for base_url in SEARCH_URLS:
    print(f"Trying: {base_url}")
    try:
        resp = requests.get(base_url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, 'html.parser')
            links = soup.find_all('a', href=True)
            for link in links:
                href = link.get('href', '')
                if '/detail/' in href and 'firmy.cz' in href:
                    full_url = href if href.startswith('http') else f"https://www.firmy.cz{href}"
                    all_urls.add(full_url)
            print(f"  Found {len(all_urls)} total URLs so far")
    except Exception as e:
        print(f"  Error: {e}")
    time.sleep(1)

# Try regional searches
for region in REGIONS:
    url = f"https://www.firmy.cz/Remesla-a-sluzby/Sportovni-sluzby/Sportovni-centra-a-sportoviste/Motokary/{region}"
    print(f"Trying region: {region}")
    try:
        resp = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.text, 'html.parser')
            links = soup.find_all('a', href=True)
            for link in links:
                href = link.get('href', '')
                if '/detail/' in href:
                    full_url = href if href.startswith('http') else f"https://www.firmy.cz{href}"
                    all_urls.add(full_url)
            print(f"  Total: {len(all_urls)}")
        time.sleep(0.5)
    except:
        pass

# Save all URLs
output_file = '/tmp/all_motokary_urls.txt'
with open(output_file, 'w') as f:
    for url in sorted(all_urls):
        f.write(url + '\n')

print(f"\n✅ Collected {len(all_urls)} unique company URLs")
print(f"💾 Saved to: {output_file}")
