import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend

# Handle optional dependencies gracefully
MATPLOTLIB_AVAILABLE = False
OPENPYXL_AVAILABLE = False

# Try to import optional dependencies
try:
    import matplotlib.pyplot as plt
    MATPLOTLIB_AVAILABLE = True
except ImportError:
    plt = None

try:
    import openpyxl
    OPENPYXL_AVAILABLE = True
except ImportError:
    openpyxl = None

# Page configuration
st.set_page_config(
    page_title="Company Data Explorer",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .filter-section {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load and cache the company data"""
    try:
        # Try to load from the main CSV file with proper dtype handling
        df = pd.read_csv(r"C:\Users\Dell\Downloads\Data.csv", low_memory=False, dtype={'nic_code': str})
        
        # Remove duplicate companies based on CIN (Corporate Identification Number)
        # CIN should be unique for each company
        if 'CIN' in df.columns:
            df = df.drop_duplicates(subset=['CIN'], keep='first')
        
        return df
    except Exception as e:
        st.error(f"Could not load the main data file. Please ensure the CSV file is available. Error: {str(e)}")
        return None

@st.cache_data
def get_filter_options(df):
    """Get available filter options from the data"""
    if df is None:
        return {}
    
    # Get unique company types and add LLP as an additional option
    company_types = sorted(df['CompanyClass'].unique().tolist())
    if 'LLP' not in company_types:
        company_types.append('LLP')
    
    options = {
        'company_types': company_types,
        'statuses': sorted(df['CompanyStatus'].unique().tolist()),
        'roc_codes': sorted(df['CompanyROCcode'].unique().tolist()),
        'states': sorted(df['CompanyStateCode'].unique().tolist()),
        'industries': sorted(df['CompanyIndustrialClassification'].unique().tolist())
    }
    return options

def filter_companies(df, filters):
    """Apply filters to the dataframe"""
    if df is None:
        return pd.DataFrame()
    
    filtered_df = df.copy()
    
    # Company Type filter
    if filters.get('company_type') and filters['company_type'] != 'All':
        # Special handling for LLP - since it's not in the data, we return empty result
        if filters['company_type'] == 'LLP':
            # Return empty dataframe since LLP is not in the actual data
            return pd.DataFrame()
        else:
            filtered_df = filtered_df[filtered_df['CompanyClass'].str.contains(filters['company_type'], case=False, na=False)]
    
    # Status filter
    if filters.get('status') and filters['status'] != 'All':
        filtered_df = filtered_df[filtered_df['CompanyStatus'].str.contains(filters['status'], case=False, na=False)]
    
    # ROC filter
    if filters.get('roc_city') and filters['roc_city'] != 'All':
        filtered_df = filtered_df[filtered_df['CompanyROCcode'].str.contains(filters['roc_city'], case=False, na=False)]
    
    # State filter
    if filters.get('state') and filters['state'] != 'All':
        filtered_df = filtered_df[filtered_df['CompanyStateCode'].str.contains(filters['state'], case=False, na=False)]
    
    # Industry filter
    if filters.get('industry') and filters['industry'] != 'All':
        if filters.get('industry_type') == 'Manufacturing':
            manufacturing_keywords = ['manufacturing', 'manufacture', 'production', 'factory']
            mask = filtered_df['CompanyIndustrialClassification'].str.contains('|'.join(manufacturing_keywords), case=False, na=False)
            if filters.get('manufacturing_subtype') and filters['manufacturing_subtype'] != 'All':
                mask = mask & filtered_df['CompanyIndustrialClassification'].str.contains(filters['manufacturing_subtype'], case=False, na=False)
            filtered_df = filtered_df[mask]
        elif filters.get('industry_type') == 'Hotels and Restaurants':
            hotel_keywords = ['hotel', 'restaurant', 'hospitality', 'catering', 'food service']
            mask = filtered_df['CompanyIndustrialClassification'].str.contains('|'.join(hotel_keywords), case=False, na=False)
            filtered_df = filtered_df[mask]
        else:
            filtered_df = filtered_df[filtered_df['CompanyIndustrialClassification'].str.contains(filters['industry'], case=False, na=False)]
    
    # Search filter
    if filters.get('search_term'):
        search_term = filters['search_term']
        # Create a more precise search that handles CIN differently from other fields
        mask = (
            filtered_df['CompanyName'].str.lower().str.contains(search_term.lower(), na=False) |
            filtered_df['CIN'].str.contains(search_term, case=False, na=False) |  # Case-insensitive match for CIN
            filtered_df['Registered_Office_Address'].str.lower().str.contains(search_term.lower(), na=False)
        )
        filtered_df = filtered_df[mask]
    
    return filtered_df

def create_visualizations(df, filtered_df):
    """Create visualizations for the data"""
    if df is None or len(df) == 0:
        return
    
    # Check if matplotlib is available
    if not MATPLOTLIB_AVAILABLE:
        st.warning("Visualizations are not available because matplotlib is not installed.")
        return
    
    # Only proceed if plt is available
    if plt is None:
        st.warning("Visualizations are not available.")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Company Status Distribution
        status_counts = df['CompanyStatus'].value_counts().head(10)
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.pie(status_counts.values, labels=status_counts.index, autopct='%1.1f%%')
        ax.set_title("Company Status Distribution")
        st.pyplot(fig)
        plt.close(fig)  # Close the figure to free memory
    
    with col2:
        # Top Industries
        industry_counts = df['CompanyIndustrialClassification'].value_counts().head(10)
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.barh(range(len(industry_counts)), industry_counts.values)
        ax.set_yticks(range(len(industry_counts)))
        ax.set_yticklabels(industry_counts.index)
        ax.set_title("Top 10 Industries")
        ax.set_xlabel("Number of Companies")
        st.pyplot(fig)
        plt.close(fig)  # Close the figure to free memory
    
    # Capital Analysis
    col3, col4 = st.columns(2)
    
    with col3:
        # Authorized Capital Distribution
        capital_data = df[df['AuthorizedCapital'] > 0]['AuthorizedCapital']
        if len(capital_data) > 0:
            fig, ax = plt.subplots(figsize=(8, 6))
            ax.hist(capital_data, bins=20, alpha=0.7)
            ax.set_title("Authorized Capital Distribution")
            ax.set_xlabel("Authorized Capital (₹)")
            ax.set_ylabel("Number of Companies")
            st.pyplot(fig)
            plt.close(fig)  # Close the figure to free memory
    
    with col4:
        # ROC Distribution
        roc_counts = df['CompanyROCcode'].value_counts().head(10)
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.bar(range(len(roc_counts)), roc_counts.values)
        ax.set_xticks(range(len(roc_counts)))
        ax.set_xticklabels(roc_counts.index, rotation=45)
        ax.set_title("Top 10 ROC Codes")
        ax.set_ylabel("Number of Companies")
        st.pyplot(fig)
        plt.close(fig)  # Close the figure to free memory

def display_company_details(company_row):
    """Display detailed company information in table format"""
    st.markdown("## 🏢 Company Details")
    
    # 1. Description of company
    st.markdown("### 1. Description of Company")
    description_fields = [
        ("Company Name", company_row.get('CompanyName', 'N/A')),
        ("CIN", company_row.get('CIN', 'N/A')),
        ("Company Class", company_row.get('CompanyClass', 'N/A')),
        ("Company Category", company_row.get('CompanyCategory', 'N/A')),
        ("Company Sub Category", company_row.get('CompanySubCategory', 'N/A')),
        ("Industrial Classification", company_row.get('CompanyIndustrialClassification', 'N/A'))
    ]
    # Filter out empty fields
    description_fields = [(field, value) for field, value in description_fields if value and value != 'N/A']
    
    if description_fields:
        description_data = {
            "S.No": range(1, len(description_fields) + 1),
            "Field": [field for field, _ in description_fields],
            "Value": [value for _, value in description_fields]
        }
        # Create DataFrame and display without index column with custom column widths
        df_desc = pd.DataFrame(description_data)
        st.dataframe(
            df_desc, 
            hide_index=True, 
            width="stretch",
            column_config={
                "S.No": st.column_config.NumberColumn(
                    "S.No",
                    width=1  # Reduce width to minimum 1 pixel
                )
            }
        )
    else:
        st.write("No description data available.")
    
    # 2. Basic Information
    st.markdown("### 2. Basic Information")
    basic_fields = [
        ("Registration Date", company_row.get('CompanyRegistrationdate_date', 'N/A')),
        ("Company Status", company_row.get('CompanyStatus', 'N/A')),
        ("Listing Status", company_row.get('Listingstatus', 'N/A')),
        ("Authorized Capital", f"₹{company_row.get('AuthorizedCapital', 'N/A'):,.2f}" if pd.notna(company_row.get('AuthorizedCapital')) else 'N/A'),
        ("Paid-up Capital", f"₹{company_row.get('PaidupCapital', 'N/A'):,.2f}" if pd.notna(company_row.get('PaidupCapital')) else 'N/A'),
        ("State", company_row.get('CompanyStateCode', 'N/A').title() if pd.notna(company_row.get('CompanyStateCode')) else 'N/A')
    ]
    # Filter out empty fields
    basic_fields = [(field, value) for field, value in basic_fields if value and value != 'N/A']
    
    if basic_fields:
        basic_data = {
            "S.No": range(1, len(basic_fields) + 1),
            "Field": [field for field, _ in basic_fields],
            "Value": [value for _, value in basic_fields]
        }
        # Create DataFrame and display without index column with custom column widths
        df_basic = pd.DataFrame(basic_data)
        st.dataframe(
            df_basic, 
            hide_index=True, 
            width="stretch",
            column_config={
                "S.No": st.column_config.NumberColumn(
                    "S.No",
                    width="small"  # Use Streamlit's optimized small width
                ),
                "Field": st.column_config.Column(
                    width="small"  # Make Field column compact
                ),
                "Value": st.column_config.Column(
                    width="medium"  # Let Value column take remaining space
                )
            }
        )
    else:
        st.write("No basic information available.")
    
    # 3. Contact Details
    st.markdown("### 3. Contact Details")
    contact_fields = [
        ("Registered Office Address", company_row.get('Registered_Office_Address', 'N/A')),
        ("ROC Code", company_row.get('CompanyROCcode', 'N/A'))
    ]
    # Filter out empty fields
    contact_fields = [(field, value) for field, value in contact_fields if value and value != 'N/A']
    
    if contact_fields:
        contact_data = {
            "S.No": range(1, len(contact_fields) + 1),
            "Field": [field for field, _ in contact_fields],
            "Value": [value for _, value in contact_fields]
        }
        # Create DataFrame and display without index column with custom column widths
        df_contact = pd.DataFrame(contact_data)
        st.dataframe(
            df_contact, 
            hide_index=True, 
            width="stretch",
            column_config={
                "S.No": st.column_config.NumberColumn(
                    "S.No",
                    width=1  # Reduce width to minimum 1 pixel
                )
            }
        )
    else:
        st.write("No contact details available.")

def main():
    """Main Streamlit application"""
    
    # Header
    st.markdown('<h1 class="main-header">🏢 Company Data Explorer</h1>', unsafe_allow_html=True)
    
    # Search functionality (moved to main content area)
    st.markdown("## 🔍 Search")
    search_term = st.text_input(
        "Search by Company Name, CIN",
        key='search_term'
    )
    # Initialize session state for filters
    if 'filters' not in st.session_state:
        st.session_state.filters = {}
    st.session_state.filters['search_term'] = search_term
    
    # Load data
    with st.spinner("Loading company data..."):
        df = load_data()
    
    if df is None:
        st.error("Failed to load data. Please check the file path and try again.")
        return
    
    # Sidebar filters
    st.sidebar.markdown("## 🔍 Filter Options")
    
    # Get filter options
    filter_options = get_filter_options(df)
    
    # Filter 1: Company Type
    st.sidebar.markdown("### Company Type")
    company_type = st.sidebar.selectbox(
        "Select Company Type",
        options=['All'] + filter_options['company_types'],
        key='company_type'
    )
    st.session_state.filters['company_type'] = company_type
    
    # Filter 2: Status
    st.sidebar.markdown("### Status")
    status = st.sidebar.selectbox(
        "Select Company Status",
        options=['All'] + filter_options['statuses'],
        key='status'
    )
    st.session_state.filters['status'] = status
    
    # Filter 3: ROC City
    st.sidebar.markdown("### ROC (Registrar of Companies)")
    roc_city = st.sidebar.selectbox(
        "Select ROC City",
        options=['All'] + filter_options['roc_codes'],
        key='roc_city'
    )
    st.session_state.filters['roc_city'] = roc_city
    
    # Filter 4: National Industrial Classification
    st.sidebar.markdown("### National Industrial Classification")
    
    # Industry Type selection
    industry_type = st.sidebar.selectbox(
        "Select Industry Type",
        options=['All', 'Manufacturing', 'Hotels and Restaurants', 'Other'],
        key='industry_type'
    )
    st.session_state.filters['industry_type'] = industry_type
    
    # Manufacturing subtype
    if industry_type == 'Manufacturing':
        manufacturing_industries = [ind for ind in filter_options['industries'] 
                                 if 'manufacturing' in ind.lower() or 'manufacture' in ind.lower()]
        manufacturing_subtype = st.sidebar.selectbox(
            "Select Manufacturing Subtype",
            options=['All'] + manufacturing_industries,
            key='manufacturing_subtype'
        )
        st.session_state.filters['manufacturing_subtype'] = manufacturing_subtype
    
    # Hotels and Restaurants
    elif industry_type == 'Hotels and Restaurants':
        hotel_industries = [ind for ind in filter_options['industries'] 
                          if any(keyword in ind.lower() for keyword in ['hotel', 'restaurant', 'hospitality', 'catering'])]
        if hotel_industries:
            hotel_subtype = st.sidebar.selectbox(
                "Select Hotel/Restaurant Subtype",
                options=['All'] + hotel_industries,
                key='hotel_subtype'
            )
            st.session_state.filters['hotel_subtype'] = hotel_subtype
    
    # General industry filter
    industry = st.sidebar.selectbox(
        "Select Specific Industry",
        options=['All'] + filter_options['industries'],
        key='industry'
    )
    st.session_state.filters['industry'] = industry
    
    # Apply filters
    filtered_df = filter_companies(df, st.session_state.filters)
    
    # Show detailed view if searching for a specific company and found exactly one match
    if search_term and len(filtered_df) == 1:
        company_details = filtered_df.iloc[0]
        display_company_details(company_details)
        return
    elif search_term and len(filtered_df) > 1:
        st.info(f"Found {len(filtered_df)} companies matching your search. Please refine your search to see detailed information for a specific company.")
    
    # Filtered Results
    st.markdown("## 📋 Filtered Results")
    
    if len(filtered_df) > 0:
        st.success(f"Found {len(filtered_df):,} companies matching your criteria!")
        
        # Display options
        display_col1 = st.columns([1])[0]
        
        with display_col1:
            results_per_page = st.selectbox(
                "Results per page",
                options=[10, 25, 50, 100],
                index=1
            )
        
        # Pagination
        total_pages = (len(filtered_df) - 1) // results_per_page + 1
        page = st.selectbox("Page", range(1, total_pages + 1))
        
        start_idx = (page - 1) * results_per_page
        end_idx = start_idx + results_per_page
        
        # Display filtered data
        display_df = filtered_df.iloc[start_idx:end_idx].copy()
        # Reset index to start from 1 instead of 0
        display_df.reset_index(drop=True, inplace=True)
        display_df.index = display_df.index + 1
        st.dataframe(
            display_df,
            width="stretch",
            height=400,
            column_config={
                display_df.index.name or "index": st.column_config.NumberColumn(
                    "Index",
                    width=1  # Reduce width of index column to minimum 1 pixel
                )
            }
        )
        
        # Export functionality
        st.markdown("## 📤 Export Data")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📊 Export to Excel"):
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"filtered_companies_{timestamp}.xlsx"
                filtered_df.to_excel(filename, index=False)
                st.success(f"Data exported to {filename}")
        
        with col2:
            if st.button("📄 Export to CSV"):
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"filtered_companies_{timestamp}.csv"
                filtered_df.to_csv(filename, index=False)
                st.success(f"Data exported to {filename}")
        
        with col3:
            if st.button("📈 Export Summary"):
                summary_data = {
                    'Total_Companies': len(df),
                    'Filtered_Companies': len(filtered_df),
                    'Active_Companies': len(df[df['CompanyStatus'] == 'Active']),
                    'Private_Companies': len(df[df['CompanyClass'] == 'Private']),
                    'Manufacturing_Companies': len(df[df['CompanyIndustrialClassification'].str.contains('manufacturing', case=False, na=False)]),
                    'Average_Authorized_Capital': df['AuthorizedCapital'].mean(),
                    'Filter_Applied_At': datetime.now().isoformat()
                }
                summary_df = pd.DataFrame([summary_data])
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"company_summary_{timestamp}.xlsx"
                summary_df.to_excel(filename, index=False)
                st.success(f"Summary exported to {filename}")
    
    else:
        st.warning("No companies found matching your criteria. Please adjust your filters.")

if __name__ == "__main__":
    main()
