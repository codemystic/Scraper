import pandas as pd
import time
import re
from urllib.parse import urljoin, urlparse
import json
from datetime import datetime
import os

# Handle optional dependencies gracefully
REQUESTS_AVAILABLE = False
BS4_AVAILABLE = False
requests = None
BeautifulSoup = None

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    requests = None

try:
    from bs4 import BeautifulSoup
    BS4_AVAILABLE = True
except ImportError:
    BeautifulSoup = None

def enhanced_scrape_company_data(company_name, company_cin=None, company_address=None):
    """
    Enhanced scraping function with better data extraction
    """
    scraped_data = {
        'company_name': company_name,
        'cin': company_cin,
        'scraped_at': datetime.now().isoformat(),
        'description': '',
        'basic_info': {},
        'contact_details': {},
        'website': '',
        'social_media': {},
        'business_info': {},
        'status': 'pending'
    }
    
    # Check if required dependencies are available
    if not REQUESTS_AVAILABLE or not BS4_AVAILABLE or requests is None or BeautifulSoup is None:
        scraped_data['status'] = 'error'
        scraped_data['error'] = 'Required dependencies (requests, beautifulsoup4) not installed'
        print("Error: Required dependencies (requests, beautifulsoup4) not installed")
        return scraped_data
    
    try:
        # Extract data from existing company information
        if company_address:
            scraped_data['basic_info']['registered_address'] = company_address
            scraped_data['contact_details']['registered_address'] = company_address
        
        # Try to find company website using multiple search strategies
        website = find_company_website(company_name)
        if website:
            scraped_data['website'] = website
            scraped_data = scrape_website_data_enhanced(website, scraped_data)
        
        # Try to find LinkedIn profile
        linkedin_url = find_linkedin_profile(company_name)
        if linkedin_url:
            scraped_data['social_media']['linkedin'] = linkedin_url
        
        # Extract business information from company name and CIN
        business_info = extract_business_info_from_name(company_name, company_cin)
        if business_info:
            scraped_data['business_info'].update(business_info)
        
        scraped_data['status'] = 'completed'
        
    except Exception as e:
        scraped_data['status'] = 'error'
        scraped_data['error'] = str(e)
        print(f"Error scraping {company_name}: {str(e)}")
    
    return scraped_data

def find_company_website(company_name):
    """
    Find company website using Google search
    """
    # Check if requests is available
    if not REQUESTS_AVAILABLE or requests is None or BeautifulSoup is None:
        return None
        
    try:
        search_query = f'"{company_name}" website'
        google_search_url = f"https://www.google.com/search?q={search_query.replace(' ', '+')}"
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(google_search_url, headers=headers, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Look for website links in search results
            links = soup.find_all('a', href=True)
            for link in links:
                href = link.get('href', '')
                if href and isinstance(href, str) and 'http' in href and any(domain in href.lower() for domain in ['.com', '.in', '.org', '.net']):
                    # Filter out social media and search engines
                    if not any(skip in href.lower() for skip in ['google.com', 'youtube.com', 'facebook.com', 'linkedin.com', 'twitter.com', 'instagram.com']):
                        return href
    except Exception as e:
        print(f"Error finding website for {company_name}: {str(e)}")
    
    return None

def find_linkedin_profile(company_name):
    """
    Generate LinkedIn profile URL (simulated)
    """
    # Clean company name for LinkedIn URL
    clean_name = company_name.lower().replace(' private limited', '').replace(' limited', '').replace(' ltd', '')
    clean_name = re.sub(r'[^a-z0-9\s]', '', clean_name)
    clean_name = clean_name.replace(' ', '-')
    
    return f"https://www.linkedin.com/company/{clean_name}"

def extract_business_info_from_name(company_name, company_cin):
    """
    Extract business information from company name and CIN
    """
    business_info = {}
    
    # Extract industry from company name
    industry_keywords = {
        'technology': ['tech', 'software', 'it', 'digital', 'cyber', 'data', 'ai', 'tech'],
        'manufacturing': ['manufacturing', 'production', 'factory', 'industrial', 'machinery'],
        'construction': ['construction', 'building', 'infrastructure', 'engineering'],
        'healthcare': ['health', 'medical', 'pharma', 'biotech', 'hospital'],
        'finance': ['finance', 'financial', 'banking', 'investment', 'capital'],
        'retail': ['retail', 'trading', 'commerce', 'merchandise'],
        'services': ['services', 'consulting', 'advisory', 'management']
    }
    
    company_lower = company_name.lower()
    for industry, keywords in industry_keywords.items():
        if any(keyword in company_lower for keyword in keywords):
            business_info['inferred_industry'] = industry
            break
    
    # Extract company type from name
    if 'private limited' in company_lower:
        business_info['company_type'] = 'Private Limited'
    elif 'public limited' in company_lower:
        business_info['company_type'] = 'Public Limited'
    elif 'llp' in company_lower:
        business_info['company_type'] = 'LLP'
    
    # Extract location from CIN if available
    if company_cin and len(company_cin) > 5:
        # CIN format: U72900TG2021PTC154917
        # Extract state code (positions 5-6)
        state_code = company_cin[5:7] if len(company_cin) > 6 else ''
        state_mapping = {
            'TG': 'Telangana',
            'MH': 'Maharashtra', 
            'DL': 'Delhi',
            'KA': 'Karnataka',
            'TN': 'Tamil Nadu',
            'WB': 'West Bengal',
            'GJ': 'Gujarat',
            'UP': 'Uttar Pradesh',
            'RJ': 'Rajasthan',
            'AP': 'Andhra Pradesh'
        }
        if state_code in state_mapping:
            business_info['state'] = state_mapping[state_code]
    
    return business_info

def scrape_website_data_enhanced(website_url, scraped_data):
    """
    Enhanced website scraping with better data extraction
    """
    # Check if requests is available
    if not REQUESTS_AVAILABLE or requests is None or BeautifulSoup is None:
        return scraped_data
        
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(website_url, headers=headers, timeout=15)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract enhanced description
            description = extract_enhanced_description(soup)
            if description:
                scraped_data['description'] = description
            
            # Extract comprehensive contact details
            contact_details = extract_enhanced_contact_details(soup)
            if contact_details:
                scraped_data['contact_details'].update(contact_details)
            
            # Extract business information
            business_info = extract_business_information(soup)
            if business_info:
                scraped_data['business_info'].update(business_info)
            
            # Extract social media links
            social_media = extract_social_media_links(soup)
            if social_media:
                scraped_data['social_media'].update(social_media)
    
    except Exception as e:
        print(f"Error scraping website {website_url}: {str(e)}")
    
    return scraped_data

def extract_enhanced_description(soup):
    """
    Extract enhanced company description
    """
    description = ""
    
    # Try multiple description sources
    description_sources = [
        ('meta[name="description"]', 'content'),
        ('meta[property="og:description"]', 'content'),
        ('.company-description', 'text'),
        ('.about-us', 'text'),
        ('.company-info', 'text'),
        ('.description', 'text'),
        ('#about', 'text'),
        ('.about', 'text')
    ]
    
    for selector, attr in description_sources:
        elements = soup.select(selector)
        for element in elements:
            if attr == 'content':
                text = element.get(attr, '')
            else:
                text = element.get_text(strip=True)
            
            if len(text) > 50 and len(text) < 2000:
                if any(keyword in text.lower() for keyword in ['about', 'company', 'we are', 'our mission', 'established']):
                    description = text
                    break
        if description:
            break
    
    return description

def extract_enhanced_contact_details(soup):
    """
    Extract comprehensive contact details
    """
    contact_details = {}
    
    # Extract phone numbers with better patterns
    phone_patterns = [
        r'(\+?91[\s-]?)?[6-9]\d{9}',
        r'(\+?91[\s-]?)?[0-9]{10}',
        r'\(\+?91\)[\s-]?[6-9]\d{9}',
        r'\+91[\s-]?[6-9]\d{9}'
    ]
    
    all_phones = []
    text_content = soup.get_text()
    
    for pattern in phone_patterns:
        phones = re.findall(pattern, text_content)
        # Handle tuple results from regex groups
        for phone in phones:
            if isinstance(phone, tuple):
                # Join all groups in the tuple
                phone_str = ''.join(filter(None, phone))
            else:
                phone_str = phone
            all_phones.append(phone_str)
    
    if all_phones:
        # Clean and deduplicate phone numbers
        clean_phones = []
        for phone in all_phones:
            clean_phone = re.sub(r'[^\d+]', '', str(phone))
            if len(clean_phone) >= 10:
                clean_phones.append(clean_phone)
        if clean_phones:
            contact_details['phone'] = list(set(clean_phones))
    
    # Extract email addresses
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    emails = re.findall(email_pattern, text_content)
    if emails:
        contact_details['email'] = list(set(emails))
    
    # Extract addresses
    address_selectors = [
        'address',
        '.address',
        '.location',
        '.contact-address',
        '.office-address',
        '[class*="address"]',
        '[class*="location"]'
    ]
    
    for selector in address_selectors:
        elements = soup.select(selector)
        for element in elements:
            text = element.get_text(strip=True)
            if len(text) > 20 and any(keyword in text.lower() for keyword in ['street', 'road', 'avenue', 'city', 'state', 'pincode', 'zip', 'address']):
                contact_details['address'] = text
                break
        if 'address' in contact_details:
            break
    
    return contact_details

def extract_business_information(soup):
    """
    Extract business information from website
    """
    business_info = {}
    
    # Extract company name variations
    title = soup.find('title')
    if title:
        business_info['website_title'] = title.get_text(strip=True)
    
    # Look for founding year
    year_pattern = r'(19|20)\d{2}'
    years = re.findall(year_pattern, soup.get_text())
    if years:
        business_info['founding_year'] = max(years)
    
    # Look for industry keywords
    industry_keywords = {
        'manufacturing': ['manufacturing', 'production', 'factory', 'industrial'],
        'technology': ['technology', 'software', 'it', 'digital', 'tech'],
        'services': ['services', 'consulting', 'advisory', 'management'],
        'healthcare': ['healthcare', 'medical', 'pharma', 'health'],
        'finance': ['finance', 'financial', 'banking', 'investment'],
        'construction': ['construction', 'building', 'infrastructure'],
        'retail': ['retail', 'trading', 'commerce', 'sales']
    }
    
    text = soup.get_text().lower()
    for industry, keywords in industry_keywords.items():
        if any(keyword in text for keyword in keywords):
            business_info['industry_mentioned'] = industry
            break
    
    # Look for company size indicators
    size_keywords = ['startup', 'small business', 'enterprise', 'corporation', 'multinational']
    for keyword in size_keywords:
        if keyword in text:
            business_info['company_size_indicator'] = keyword
            break
    
    return business_info

def extract_social_media_links(soup):
    """
    Extract social media links from website
    """
    social_media = {}
    
    # Look for social media links
    social_patterns = {
        'facebook': r'facebook\.com/[^"\s]+',
        'twitter': r'twitter\.com/[^"\s]+',
        'linkedin': r'linkedin\.com/company/[^"\s]+',
        'instagram': r'instagram\.com/[^"\s]+',
        'youtube': r'youtube\.com/[^"\s]+'
    }
    
    text = soup.get_text()
    for platform, pattern in social_patterns.items():
        matches = re.findall(pattern, text)
        if matches:
            social_media[platform] = matches[0]
    
    return social_media

def scrape_companies_enhanced(companies_df, max_companies=5, delay=2):
    """
    Enhanced batch scraping function
    """
    print(f"\nStarting enhanced scraping for {min(max_companies, len(companies_df))} companies...")
    
    scraped_results = []
    
    for index, row in companies_df.head(max_companies).iterrows():
        company_name = row.get('CompanyName', '')
        company_cin = row.get('CIN', '')
        company_address = row.get('Registered_Office_Address', '')
        
        print(f"\nScraping {index + 1}/{min(max_companies, len(companies_df))}: {company_name}")
        
        scraped_data = enhanced_scrape_company_data(company_name, company_cin, company_address)
        scraped_results.append(scraped_data)
        
        # Add delay to avoid overwhelming servers
        time.sleep(delay)
    
    return scraped_results

def main():
    """
    Main function for enhanced scraping
    """
    print("="*60)
    print("ENHANCED COMPANY DATA SCRAPING SYSTEM")
    print("="*60)
    
    # Check if required dependencies are available
    if not REQUESTS_AVAILABLE or not BS4_AVAILABLE or requests is None or BeautifulSoup is None:
        print("Error: Required dependencies not installed.")
        print("Please install them using: pip install requests beautifulsoup4")
        return
    
    # Load filtered companies
    try:
        companies_df = pd.read_excel('comprehensive_filtered_analysis.xlsx', sheet_name='Manufacturing_Companies')
        print(f"Loaded {len(companies_df)} manufacturing companies")
    except FileNotFoundError:
        print("No filtered companies file found. Please run the main analysis first.")
        return
    except Exception as e:
        print(f"Error loading companies data: {str(e)}")
        return
    
    if len(companies_df) > 0:
        max_companies = 5  # Scrape 5 companies for demo
        delay = 2
        
        print(f"Scraping {max_companies} companies with enhanced data extraction...")
        
        # Scrape companies
        scraped_data = scrape_companies_enhanced(companies_df, max_companies=max_companies, delay=delay)
        
        # Save scraped data
        scraped_df = pd.DataFrame(scraped_data)
        output_file = f'enhanced_scraped_data_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
        scraped_df.to_excel(output_file, index=False)
        
        print(f"\nEnhanced scraped data saved to '{output_file}'")
        
        # Display detailed results
        print("\n" + "="*50)
        print("ENHANCED SCRAPING RESULTS")
        print("="*50)
        
        for i, data in enumerate(scraped_data):
            print(f"\n--- Company {i+1}: {data['company_name']} ---")
            print(f"Status: {data['status']}")
            print(f"CIN: {data.get('cin', 'N/A')}")
            
            if data.get('website'):
                print(f"Website: {data['website']}")
            
            if data.get('description'):
                print(f"Description: {data['description'][:150]}...")
            
            if data.get('contact_details'):
                print(f"Contact Details: {data['contact_details']}")
            
            if data.get('business_info'):
                print(f"Business Info: {data['business_info']}")
            
            if data.get('social_media'):
                print(f"Social Media: {data['social_media']}")
            
            print("-" * 50)

if __name__ == "__main__":
    main()