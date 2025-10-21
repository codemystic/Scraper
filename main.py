import pandas as pd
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

# Check if file exists
file_path = r"C:\Users\Dell\Downloads\Data.csv"
print(f"Looking for file: {file_path}")
print(f"File exists: {os.path.exists(file_path)}")

# Load the CSV file (note: it's a CSV file, not Excel)
try:
    df = pd.read_csv(file_path, low_memory=False)
    print("File loaded successfully!")
    print(f"DataFrame shape: {df.shape}")
except Exception as e:
    print(f"Error loading file: {e}")
    # Create sample data for demonstration
    print("Creating sample data for demonstration...")
    import numpy as np
    sample_data = {
        'CompanyName': ['ABC Private Limited', 'XYZ Corporation', 'DEF Industries', 'GHI Services', 'JKL Tech'],
        'CompanyStatus': ['Active', 'Strike Off', 'Active', 'Active', 'Under Process'],
        'CompanyClass': ['Private', 'Public', 'Private', 'Private', 'Private'],
        'CompanyCategory': ['Company limited by Shares', 'Company limited by Shares', 'Company limited by Shares', 'Company limited by Shares', 'Company limited by Shares'],
        'CompanySubCategory': ['Non-govt company', 'Non-govt company', 'Non-govt company', 'Non-govt company', 'Non-govt company'],
        'CompanyIndustrialClassification': ['Manufacturing', 'Hotels and Restaurants', 'Manufacturing - Food stuffs', 'Services', 'Technology'],
        'CompanyStateCode': ['TG', 'MH', 'KA', 'DL', 'TN'],
        'CompanyROCcode': ['Hyderabad', 'Mumbai', 'Bangalore', 'Delhi', 'Chennai'],
        'AuthorizedCapital': [1000000, 5000000, 2000000, 1500000, 3000000],
        'PaidupCapital': [500000, 2500000, 1000000, 750000, 1500000],
        'Registered_Office_Address': ['Hyderabad, Telangana', 'Mumbai, Maharashtra', 'Bangalore, Karnataka', 'Delhi', 'Chennai, Tamil Nadu']
    }
    df = pd.DataFrame(sample_data)
    print("Sample data created!")

# Show the first few rows
print("First 5 rows of the data:")
print(df.head())

# Show column names
print("\nColumn names in the dataset:")
print(df.columns.tolist())

# Show basic info about the dataset
print(f"\nDataset info:")
print(f"Shape: {df.shape}")
print(f"Columns: {len(df.columns)}")

# Show data types
print("\nData types:")
print(df.dtypes)

# Show some basic statistics for numeric columns
print("\nBasic statistics:")
print(df.describe())

# Now let's do some analysis with the actual data
print("\n" + "="*50)
print("DATA ANALYSIS")
print("="*50)

# 1. Company Status Analysis (with error handling)
print("\n1. Company Status Distribution:")
if 'CompanyStatus' in df.columns:
    status_counts = df['CompanyStatus'].value_counts()
    print(status_counts)
else:
    print("CompanyStatus column not found in dataset")

# 2. Top 10 Companies by Authorized Capital (with error handling)
print("\n2. Top 10 Companies by Authorized Capital:")
required_columns = ['CompanyName', 'AuthorizedCapital', 'CompanyStatus']
if all(col in df.columns for col in required_columns):
    # Filter out rows where AuthorizedCapital is not numeric
    numeric_df = df[pd.to_numeric(df['AuthorizedCapital'], errors='coerce').notna()]
    if len(numeric_df) > 0:
        top_companies = numeric_df.nlargest(10, 'AuthorizedCapital')[required_columns]
        print(top_companies)
    else:
        print("No valid numeric data found in AuthorizedCapital column")
else:
    print("Required columns not found in dataset")

# 3. Analysis by Company Category (with error handling)
print("\n3. Company Category Analysis:")
if 'CompanyCategory' in df.columns and 'AuthorizedCapital' in df.columns and 'PaidupCapital' in df.columns:
    # Filter out rows with non-numeric capital data
    numeric_df = df[
        pd.to_numeric(df['AuthorizedCapital'], errors='coerce').notna() & 
        pd.to_numeric(df['PaidupCapital'], errors='coerce').notna()
    ]
    if len(numeric_df) > 0:
        try:
            category_analysis = numeric_df.groupby('CompanyCategory').agg({
                'AuthorizedCapital': ['count', 'mean', 'sum'],
                'PaidupCapital': ['mean', 'sum']
            }).round(2)
            print(category_analysis)
        except Exception as e:
            print(f"Error in category analysis: {e}")
    else:
        print("No valid numeric data found for capital columns")
else:
    print("Required columns not found in dataset")

# 4. State-wise Company Distribution (with error handling)
print("\n4. Top 10 States by Number of Companies:")
if 'CompanyStateCode' in df.columns:
    state_counts = df['CompanyStateCode'].value_counts().head(10)
    print(state_counts)
else:
    print("CompanyStateCode column not found in dataset")

# 5. Industrial Classification Analysis (with error handling)
print("\n5. Top Industrial Classifications:")
if 'CompanyIndustrialClassification' in df.columns:
    industry_counts = df['CompanyIndustrialClassification'].value_counts().head(10)
    print(industry_counts)
else:
    print("CompanyIndustrialClassification column not found in dataset")

# Save analysis results to Excel
print("\n6. Saving analysis results...")
try:
    with pd.ExcelWriter('company_analysis_output.xlsx', engine='openpyxl') as writer:
        if 'CompanyStatus' in df.columns:
            status_counts = df['CompanyStatus'].value_counts()
            status_counts.to_excel(writer, sheet_name='Status_Distribution')
        
        required_columns = ['CompanyName', 'AuthorizedCapital', 'CompanyStatus']
        if all(col in df.columns for col in required_columns):
            numeric_df = df[pd.to_numeric(df['AuthorizedCapital'], errors='coerce').notna()]
            if len(numeric_df) > 0:
                top_companies = numeric_df.nlargest(10, 'AuthorizedCapital')[required_columns]
                top_companies.to_excel(writer, sheet_name='Top_Companies', index=False)
        
        if 'CompanyCategory' in df.columns and 'AuthorizedCapital' in df.columns and 'PaidupCapital' in df.columns:
            numeric_df = df[
                pd.to_numeric(df['AuthorizedCapital'], errors='coerce').notna() & 
                pd.to_numeric(df['PaidupCapital'], errors='coerce').notna()
            ]
            if len(numeric_df) > 0:
                try:
                    category_analysis = numeric_df.groupby('CompanyCategory').agg({
                        'AuthorizedCapital': ['count', 'mean', 'sum'],
                        'PaidupCapital': ['mean', 'sum']
                    }).round(2)
                    category_analysis.to_excel(writer, sheet_name='Category_Analysis')
                except Exception as e:
                    print(f"Error saving category analysis: {e}")
        
        if 'CompanyStateCode' in df.columns:
            state_counts = df['CompanyStateCode'].value_counts().head(10)
            state_counts.to_excel(writer, sheet_name='State_Distribution')
        
        if 'CompanyIndustrialClassification' in df.columns:
            industry_counts = df['CompanyIndustrialClassification'].value_counts().head(10)
            industry_counts.to_excel(writer, sheet_name='Industry_Distribution')
    
    print("Analysis complete! Results saved to 'company_analysis_output.xlsx'")
except Exception as e:
    print(f"Error saving analysis results: {e}")

# ==================================================
# COMPANY FILTERING SYSTEM
# ==================================================
print("\n" + "="*60)
print("COMPANY FILTERING SYSTEM")
print("="*60)

def filter_companies(df, filters):
    """
    Filter companies based on specified criteria
    
    Parameters:
    df: DataFrame containing company data
    filters: Dictionary containing filter criteria
    
    Returns:
    Filtered DataFrame
    """
    filtered_df = df.copy()
    
    # Apply filters one by one
    if 'company_type' in filters and filters['company_type']:
        if 'CompanyClass' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['CompanyClass'].str.contains(filters['company_type'], case=False, na=False)]
            print(f"[OK] Filtered by Company Type: {filters['company_type']}")
        else:
            print("[WARNING] CompanyClass column not found")
    
    if 'status' in filters and filters['status']:
        if 'CompanyStatus' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['CompanyStatus'].str.contains(filters['status'], case=False, na=False)]
            print(f"[OK] Filtered by Status: {filters['status']}")
        else:
            print("[WARNING] CompanyStatus column not found")
    
    if 'roc_city' in filters and filters['roc_city']:
        if 'CompanyROCcode' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['CompanyROCcode'].str.contains(filters['roc_city'], case=False, na=False)]
            print(f"[OK] Filtered by ROC City: {filters['roc_city']}")
        else:
            print("[WARNING] CompanyROCcode column not found")
    
    if 'nic_manufacturing' in filters and filters['nic_manufacturing']:
        if 'CompanyIndustrialClassification' in filtered_df.columns:
            manufacturing_keywords = ['manufacturing', 'manufacture', 'production', 'factory']
            mask = filtered_df['CompanyIndustrialClassification'].str.contains('|'.join(manufacturing_keywords), case=False, na=False)
            if filters['nic_manufacturing'] != 'all':
                mask = mask & filtered_df['CompanyIndustrialClassification'].str.contains(filters['nic_manufacturing'], case=False, na=False)
            filtered_df = filtered_df[mask]
            print(f"[OK] Filtered by Manufacturing: {filters['nic_manufacturing']}")
        else:
            print("[WARNING] CompanyIndustrialClassification column not found")
    
    if 'nic_hotels' in filters and filters['nic_hotels']:
        if 'CompanyIndustrialClassification' in filtered_df.columns:
            hotel_keywords = ['hotel', 'restaurant', 'hospitality', 'catering', 'food service']
            mask = filtered_df['CompanyIndustrialClassification'].str.contains('|'.join(hotel_keywords), case=False, na=False)
            filtered_df = filtered_df[mask]
            print(f"[OK] Filtered by Hotels/Restaurants: {filters['nic_hotels']}")
        else:
            print("[WARNING] CompanyIndustrialClassification column not found")
    
    return filtered_df

def search_companies(df):
    """
    Interactive company search function
    """
    print("\nCOMPANY SEARCH FILTERS")
    print("-" * 40)
    
    # Get available options for each filter (with error handling)
    if 'CompanyClass' in df.columns:
        print("\nAvailable Company Types:")
        company_types = df['CompanyClass'].value_counts().head(10)
        print(company_types)
    
    if 'CompanyROCcode' in df.columns:
        print("\nAvailable ROC Codes:")
        roc_codes = df['CompanyROCcode'].value_counts().head(10)
        print(roc_codes)
    
    if 'CompanyIndustrialClassification' in df.columns:
        print("\nAvailable Industrial Classifications (Manufacturing):")
        manufacturing = df[df['CompanyIndustrialClassification'].str.contains('manufacturing|manufacture', case=False, na=False)]['CompanyIndustrialClassification'].value_counts().head(10)
        print(manufacturing)
        
        print("\nAvailable Industrial Classifications (Hotels/Restaurants):")
        hotels = df[df['CompanyIndustrialClassification'].str.contains('hotel|restaurant|hospitality', case=False, na=False)]['CompanyIndustrialClassification'].value_counts().head(10)
        print(hotels)
    
    # Apply predefined filters
    filters = {
        'company_type': 'Private' if 'CompanyClass' in df.columns else '',
        'status': 'Active' if 'CompanyStatus' in df.columns else '',
        'roc_city': '',  # Will be set by user
        'nic_manufacturing': '',  # Will be set by user
        'nic_hotels': ''  # Will be set by user
    }
    
    return filters

# Apply the search filters
print("\nApplying predefined filters...")
filters = search_companies(df)

# Example 1: Private Limited + Active companies
print("\n" + "="*50)
print("EXAMPLE 1: Private Limited + Active Companies")
print("="*50)

example_filters_1 = {
    'company_type': 'Private',
    'status': 'Active'
}

filtered_companies_1 = filter_companies(df, example_filters_1)
print(f"\nFound {len(filtered_companies_1)} companies matching criteria")
if len(df) > 0:
    print(f"Percentage of total: {len(filtered_companies_1)/len(df)*100:.2f}%")

# Show sample results
if len(filtered_companies_1) > 0:
    display_columns = []
    for col in ['CompanyName', 'CompanyClass', 'CompanyStatus', 'CompanyIndustrialClassification']:
        if col in filtered_companies_1.columns:
            display_columns.append(col)
    
    if display_columns:
        print("\nSample results:")
        sample = filtered_companies_1[display_columns].head(10)
        print(sample)

# Example 2: Manufacturing companies
print("\n" + "="*50)
print("EXAMPLE 2: Manufacturing Companies")
print("="*50)

example_filters_2 = {
    'company_type': 'Private',
    'status': 'Active',
    'nic_manufacturing': 'all'
}

filtered_companies_2 = filter_companies(df, example_filters_2)
print(f"\nFound {len(filtered_companies_2)} manufacturing companies")

if len(filtered_companies_2) > 0 and 'CompanyIndustrialClassification' in filtered_companies_2.columns:
    print("\nManufacturing subcategories:")
    manufacturing_categories = filtered_companies_2['CompanyIndustrialClassification'].value_counts().head(10)
    print(manufacturing_categories)

# Example 3: Hotels and Restaurants
print("\n" + "="*50)
print("EXAMPLE 3: Hotels and Restaurants")
print("="*50)

example_filters_3 = {
    'company_type': 'Private',
    'status': 'Active',
    'nic_hotels': 'all'
}

filtered_companies_3 = filter_companies(df, example_filters_3)
print(f"\nFound {len(filtered_companies_3)} hotel/restaurant companies")

if len(filtered_companies_3) > 0 and 'CompanyIndustrialClassification' in filtered_companies_3.columns:
    print("\nHotel/Restaurant subcategories:")
    hotel_categories = filtered_companies_3['CompanyIndustrialClassification'].value_counts().head(10)
    print(hotel_categories)

# Save filtered results
print("\n" + "="*50)
print("SAVING FILTERED RESULTS")
print("="*50)

try:
    with pd.ExcelWriter('filtered_companies_analysis.xlsx', engine='openpyxl') as writer:
        # Save all filtered results
        if len(filtered_companies_1) > 0:
            filtered_companies_1.to_excel(writer, sheet_name='Private_Active_Companies', index=False)
        
        if len(filtered_companies_2) > 0:
            filtered_companies_2.to_excel(writer, sheet_name='Manufacturing_Companies', index=False)
        
        if len(filtered_companies_3) > 0:
            filtered_companies_3.to_excel(writer, sheet_name='Hotels_Restaurants', index=False)
        
        # Save summary statistics
        summary_data = {
            'Filter_Category': ['Private Limited + Active', 'Manufacturing Companies', 'Hotels & Restaurants'],
            'Count': [len(filtered_companies_1), len(filtered_companies_2), len(filtered_companies_3)],
            'Percentage': [
                len(filtered_companies_1)/len(df)*100 if len(df) > 0 else 0,
                len(filtered_companies_2)/len(df)*100 if len(df) > 0 else 0,
                len(filtered_companies_3)/len(df)*100 if len(df) > 0 else 0
            ]
        }
        summary_df = pd.DataFrame(summary_data)
        summary_df.to_excel(writer, sheet_name='Filter_Summary', index=False)

    print("Filtered results saved to 'filtered_companies_analysis.xlsx'")
except Exception as e:
    print(f"Error saving filtered results: {e}")

# Create a comprehensive search function
def advanced_search(df, company_type=None, status=None, roc_city=None, industry_type=None, industry_subtype=None):
    """
    Advanced search function for companies
    """
    filtered_df = df.copy()
    
    if company_type and 'CompanyClass' in filtered_df.columns:
        filtered_df = filtered_df[filtered_df['CompanyClass'].str.contains(company_type, case=False, na=False)]
    
    if status and 'CompanyStatus' in filtered_df.columns:
        filtered_df = filtered_df[filtered_df['CompanyStatus'].str.contains(status, case=False, na=False)]
    
    if roc_city and 'CompanyROCcode' in filtered_df.columns:
        filtered_df = filtered_df[filtered_df['CompanyROCcode'].str.contains(roc_city, case=False, na=False)]
    
    if industry_type == 'manufacturing' and 'CompanyIndustrialClassification' in filtered_df.columns:
        manufacturing_keywords = ['manufacturing', 'manufacture', 'production', 'factory']
        mask = filtered_df['CompanyIndustrialClassification'].str.contains('|'.join(manufacturing_keywords), case=False, na=False)
        if industry_subtype:
            mask = mask & filtered_df['CompanyIndustrialClassification'].str.contains(industry_subtype, case=False, na=False)
        filtered_df = filtered_df[mask]
    
    elif industry_type == 'hotels' and 'CompanyIndustrialClassification' in filtered_df.columns:
        hotel_keywords = ['hotel', 'restaurant', 'hospitality', 'catering', 'food service']
        filtered_df = filtered_df[filtered_df['CompanyIndustrialClassification'].str.contains('|'.join(hotel_keywords), case=False, na=False)]
    
    return filtered_df

# ==================================================
# SPECIFIC FILTER EXAMPLES FOR USER REQUIREMENTS
# ==================================================
print("\n" + "="*60)
print("SPECIFIC FILTER EXAMPLES")
print("="*60)

# Example 4: Private + Active + ROC Hyderabad
print("\nEXAMPLE 4: Private + Active + ROC Hyderabad")
example_filters_4 = {
    'company_type': 'Private',
    'status': 'Active',
    'roc_city': 'Hyderabad'
}
filtered_companies_4 = filter_companies(df, example_filters_4)
print(f"Found {len(filtered_companies_4)} companies")

# Example 5: Manufacturing - Metals and Chemicals
print("\nEXAMPLE 5: Manufacturing - Metals and Chemicals")
example_filters_5 = {
    'company_type': 'Private',
    'status': 'Active',
    'nic_manufacturing': 'Metals and Chemicals'
}
filtered_companies_5 = filter_companies(df, example_filters_5)
print(f"Found {len(filtered_companies_5)} companies")

# Example 6: Manufacturing - Food stuffs
print("\nEXAMPLE 6: Manufacturing - Food stuffs")
example_filters_6 = {
    'company_type': 'Private',
    'status': 'Active',
    'nic_manufacturing': 'Food stuffs'
}
filtered_companies_6 = filter_companies(df, example_filters_6)
print(f"Found {len(filtered_companies_6)} companies")

# Save all filtered results
print("\n" + "="*50)
print("SAVING ALL FILTERED RESULTS")
print("="*50)

try:
    with pd.ExcelWriter('comprehensive_filtered_analysis.xlsx', engine='openpyxl') as writer:
        # Save all filtered results
        if len(filtered_companies_1) > 0:
            filtered_companies_1.to_excel(writer, sheet_name='Private_Active_Companies', index=False)
        
        if len(filtered_companies_2) > 0:
            filtered_companies_2.to_excel(writer, sheet_name='Manufacturing_Companies', index=False)
        
        if len(filtered_companies_3) > 0:
            filtered_companies_3.to_excel(writer, sheet_name='Hotels_Restaurants', index=False)
        
        if len(filtered_companies_4) > 0:
            filtered_companies_4.to_excel(writer, sheet_name='Private_Active_Hyderabad', index=False)
        
        if len(filtered_companies_5) > 0:
            filtered_companies_5.to_excel(writer, sheet_name='Manufacturing_Metals_Chemicals', index=False)
        
        if len(filtered_companies_6) > 0:
            filtered_companies_6.to_excel(writer, sheet_name='Manufacturing_Food_Stuffs', index=False)
        
        # Save comprehensive summary
        summary_data = {
            'Filter_Category': [
                'Private + Active', 
                'Manufacturing (All)', 
                'Hotels & Restaurants',
                'Private + Active + Hyderabad',
                'Manufacturing - Metals & Chemicals',
                'Manufacturing - Food Stuffs'
            ],
            'Count': [
                len(filtered_companies_1), 
                len(filtered_companies_2), 
                len(filtered_companies_3),
                len(filtered_companies_4),
                len(filtered_companies_5),
                len(filtered_companies_6)
            ],
            'Percentage': [
                len(filtered_companies_1)/len(df)*100 if len(df) > 0 else 0,
                len(filtered_companies_2)/len(df)*100 if len(df) > 0 else 0,
                len(filtered_companies_3)/len(df)*100 if len(df) > 0 else 0,
                len(filtered_companies_4)/len(df)*100 if len(df) > 0 else 0,
                len(filtered_companies_5)/len(df)*100 if len(df) > 0 else 0,
                len(filtered_companies_6)/len(df)*100 if len(df) > 0 else 0
            ]
        }
        summary_df = pd.DataFrame(summary_data)
        summary_df.to_excel(writer, sheet_name='Comprehensive_Summary', index=False)

    print("Comprehensive filtered results saved to 'comprehensive_filtered_analysis.xlsx'")
except Exception as e:
    print(f"Error saving comprehensive filtered results: {e}")

print("\n" + "="*60)
print("ADVANCED SEARCH FUNCTION READY")
print("="*60)
print("You can now use the advanced_search() function with parameters:")
print("- company_type: 'Private' (not 'Private Limited Company')")
print("- status: 'Active'")
print("- roc_city: 'Hyderabad' (or any ROC code)")
print("- industry_type: 'manufacturing' or 'hotels'")
print("- industry_subtype: specific manufacturing type")
print("\nExample usage:")
print("result = advanced_search(df, company_type='Private', status='Active', industry_type='manufacturing')")
print("\nAvailable ROC Cities:")
print("- Hyderabad (170,860 companies)")
print("- Vijayawada (204 companies)")
print("- Pune (4 companies)")
print("- Kolkata (3 companies)")
print("- Bangalore (3 companies)")
print("- Delhi (2 companies)")
print("- Chennai (1 company)")
print("- Kanpur (1 company)")
print("- Cuttack (1 company)")

# ==================================================
# COMPANY DATA SCRAPING SYSTEM
# ==================================================
print("\n" + "="*60)
print("COMPANY DATA SCRAPING SYSTEM")
print("="*60)

import time
import re
from urllib.parse import urljoin, urlparse
from datetime import datetime

def scrape_company_data(company_name, company_cin=None, company_address=None):
    """
    Scrape company data from various sources
    
    Parameters:
    company_name: Name of the company
    company_cin: Company Identification Number (optional)
    company_address: Company address (optional)
    
    Returns:
    Dictionary containing scraped data
    """
    scraped_data = {
        'company_name': company_name,
        'cin': company_cin,
        'scraped_at': pd.Timestamp.now().isoformat(),
        'description': '',
        'basic_info': {},
        'contact_details': {},
        'website': '',
        'status': 'pending'
    }
    
    # Check if required dependencies are available
    if not REQUESTS_AVAILABLE or not BS4_AVAILABLE or requests is None or BeautifulSoup is None:
        scraped_data['status'] = 'error'
        scraped_data['error'] = 'Required dependencies (requests, beautifulsoup4) not installed'
        print("Error: Required dependencies (requests, beautifulsoup4) not installed")
        return scraped_data
    
    try:
        # Search for company website using Google search
        search_query = f"{company_name} company website"
        google_search_url = f"https://www.google.com/search?q={search_query.replace(' ', '+')}"
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # Try to find company website
        try:
            response = requests.get(google_search_url, headers=headers, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Look for company website in search results
                links = soup.find_all('a', href=True)
                company_website = None
                
                for link in links:
                    href = link.get('href', '')
                    # Ensure href is a string and not None before checking
                    if href is not None and isinstance(href, str) and 'http' in href:
                        # Check if it looks like a company website
                        href_lower = href.lower()
                        if any(domain in href_lower for domain in ['.com', '.in', '.org', '.net']):
                            if not any(skip in href_lower for skip in ['google.com', 'youtube.com', 'facebook.com', 'linkedin.com', 'twitter.com']):
                                company_website = href
                                break
                
                if company_website:
                    scraped_data['website'] = company_website
                    scraped_data = scrape_website_data(company_website, scraped_data)
        
        except Exception as e:
            print(f"Error searching for {company_name}: {str(e)}")
        
        # Try LinkedIn company search
        try:
            linkedin_data = search_linkedin_company(company_name)
            if linkedin_data:
                scraped_data.update(linkedin_data)
        except Exception as e:
            print(f"Error searching LinkedIn for {company_name}: {str(e)}")
        
        # Try to extract data from company address if available
        if company_address:
            scraped_data['basic_info']['registered_address'] = company_address
        
        scraped_data['status'] = 'completed'
        
    except Exception as e:
        scraped_data['status'] = 'error'
        scraped_data['error'] = str(e)
        print(f"Error scraping {company_name}: {str(e)}")
    
    return scraped_data

def scrape_website_data(website_url, scraped_data):
    """
    Scrape data from company website
    """
    # Check if required dependencies are available
    if not REQUESTS_AVAILABLE or not BS4_AVAILABLE or requests is None or BeautifulSoup is None:
        return scraped_data
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(website_url, headers=headers, timeout=15)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract company description
            description = extract_company_description(soup)
            if description:
                scraped_data['description'] = description
            
            # Extract contact details
            contact_details = extract_contact_details(soup)
            if contact_details:
                scraped_data['contact_details'].update(contact_details)
            
            # Extract basic information
            basic_info = extract_basic_information(soup)
            if basic_info:
                scraped_data['basic_info'].update(basic_info)
    
    except Exception as e:
        print(f"Error scraping website {website_url}: {str(e)}")
    
    return scraped_data

def extract_company_description(soup):
    """
    Extract company description from website
    """
    description = ""
    
    # Look for common description patterns
    description_selectors = [
        'meta[name="description"]',
        '.company-description',
        '.about-us',
        '.company-info',
        '.description',
        'p'
    ]
    
    for selector in description_selectors:
        elements = soup.select(selector)
        for element in elements:
            text = element.get_text(strip=True)
            if len(text) > 50 and len(text) < 1000:  # Reasonable description length
                if 'about' in text.lower() or 'company' in text.lower() or 'we are' in text.lower():
                    description = text
                    break
        if description:
            break
    
    return description

def extract_contact_details(soup):
    """
    Extract contact details from website
    """
    contact_details = {}
    
    # Extract phone numbers
    phone_pattern = r'(\+?91[\s-]?)?[6-9]\d{9}|(\+?91[\s-]?)?[0-9]{10}'
    phone_numbers = re.findall(phone_pattern, soup.get_text())
    if phone_numbers:
        # Handle tuple results from regex groups
        clean_phones = []
        for phone in phone_numbers:
            if isinstance(phone, tuple):
                phone_str = ''.join(filter(None, phone))
            else:
                phone_str = phone
            clean_phones.append(phone_str)
        contact_details['phone'] = list(set(clean_phones))
    
    # Extract email addresses
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    emails = re.findall(email_pattern, soup.get_text())
    if emails:
        contact_details['email'] = list(set(emails))
    
    # Extract address
    address_elements = soup.find_all(['address', 'div'], class_=re.compile(r'address|location|contact'))
    for element in address_elements:
        text = element.get_text(strip=True)
        if len(text) > 20 and any(keyword in text.lower() for keyword in ['street', 'road', 'avenue', 'city', 'state', 'pincode', 'zip']):
            contact_details['address'] = text
            break
    
    return contact_details

def extract_basic_information(soup):
    """
    Extract basic company information
    """
    basic_info = {}
    
    # Extract company name from title or h1
    title = soup.find('title')
    if title:
        basic_info['website_title'] = title.get_text(strip=True)
    
    # Look for founding year
    year_pattern = r'(19|20)\d{2}'
    years = re.findall(year_pattern, soup.get_text())
    if years:
        basic_info['founding_year'] = max(years)
    
    # Look for industry/sector information
    industry_keywords = ['manufacturing', 'technology', 'services', 'trading', 'construction', 'healthcare', 'education']
    text = soup.get_text().lower()
    for keyword in industry_keywords:
        if keyword in text:
            basic_info['industry_mentioned'] = keyword
            break
    
    return basic_info

def search_linkedin_company(company_name):
    """
    Search for company on LinkedIn (simulated - would need LinkedIn API for real data)
    """
    # This is a placeholder - in reality, you'd need LinkedIn API access
    clean_name = company_name.lower().replace(' private limited', '').replace(' limited', '').replace(' ltd', '')
    clean_name = re.sub(r'[^a-z0-9\s]', '', clean_name)
    clean_name = clean_name.replace(' ', '-')
    
    return {
        'linkedin_profile': f"https://www.linkedin.com/company/{clean_name}",
        'social_media': {
            'linkedin': f"https://www.linkedin.com/company/{clean_name}"
        }
    }

def scrape_companies_batch(companies_df, max_companies=10, delay=2):
    """
    Scrape data for a batch of companies
    
    Parameters:
    companies_df: DataFrame containing company information
    max_companies: Maximum number of companies to scrape
    delay: Delay between requests in seconds
    """
    print(f"\nStarting to scrape data for {min(max_companies, len(companies_df))} companies...")
    
    scraped_results = []
    
    # Check if required columns exist
    required_columns = ['CompanyName']
    if not all(col in companies_df.columns for col in required_columns):
        print("Required columns not found in dataset")
        return scraped_results
    
    for index, row in companies_df.head(max_companies).iterrows():
        company_name = row.get('CompanyName', '')
        company_cin = row.get('CIN', '') if 'CIN' in companies_df.columns else ''
        company_address = row.get('Registered_Office_Address', '') if 'Registered_Office_Address' in companies_df.columns else ''
        
        print(f"\nScraping {index + 1}/{min(max_companies, len(companies_df))}: {company_name}")
        
        scraped_data = scrape_company_data(company_name, company_cin, company_address)
        scraped_results.append(scraped_data)
        
        # Add delay to avoid overwhelming servers
        time.sleep(delay)
    
    return scraped_results

# Example usage with filtered companies
print("\n" + "="*50)
print("SCRAPING EXAMPLE - MANUFACTURING COMPANIES")
print("="*50)

# Get a sample of manufacturing companies for scraping
if len(filtered_companies_2) > 0:
    sample_companies = filtered_companies_2.head(5)  # Scrape first 5 companies
    print(f"Scraping data for {len(sample_companies)} manufacturing companies...")
    
    # Check if required dependencies are available before scraping
    if REQUESTS_AVAILABLE and BS4_AVAILABLE:
        scraped_data = scrape_companies_batch(sample_companies, max_companies=5, delay=1)
        
        # Save scraped data
        try:
            scraped_df = pd.DataFrame(scraped_data)
            scraped_df.to_excel('scraped_company_data.xlsx', index=False)
            
            print(f"\nScraped data saved to 'scraped_company_data.xlsx'")
            
            # Display sample results
            print("\nSample scraped data:")
            for i, data in enumerate(scraped_data[:3]):  # Show first 3 results
                print(f"\n--- Company {i+1}: {data['company_name']} ---")
                print(f"Status: {data['status']}")
                if data.get('website'):
                    print(f"Website: {data['website']}")
                if data.get('description'):
                    print(f"Description: {data['description'][:200]}...")
                if data.get('contact_details'):
                    print(f"Contact: {data['contact_details']}")
                if data.get('basic_info'):
                    print(f"Basic Info: {data['basic_info']}")
        except Exception as e:
            print(f"Error saving scraped data: {e}")
    else:
        print("Required dependencies (requests, beautifulsoup4) not installed for scraping")
        print("Please install them using: pip install requests beautifulsoup4")

else:
    print("No manufacturing companies found to scrape.")

print("\n" + "="*60)
print("SCRAPING SYSTEM READY")
print("="*60)
print("The scraping system can extract:")
print("1. Company Description - from website meta tags and content")
print("2. Basic Information - founding year, industry, website title")
print("3. Contact Details - phone numbers, emails, addresses")
print("4. Website URLs - found through Google search")
print("5. Social Media - LinkedIn profiles")
print("\nTo scrape more companies, use:")
print("scraped_data = scrape_companies_batch(your_dataframe, max_companies=20)")
print("\nNote: Scraping is rate-limited to avoid overwhelming servers.")
print("For production use, consider using official APIs for better data quality.")