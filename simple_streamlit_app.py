import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime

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
        # Try to load from the main CSV file
        df = pd.read_csv(r"C:\Users\Dell\Downloads\Data.csv")
        return df
    except:
        st.error("Could not load the main data file. Please ensure the CSV file is available.")
        return None

@st.cache_data
def get_filter_options(df):
    """Get available filter options from the data"""
    if df is None:
        return {}
    
    # Get company types and add LLP if not present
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
        search_term = filters['search_term'].lower()
        mask = (
            filtered_df['CompanyName'].str.lower().str.contains(search_term, na=False) |
            filtered_df['CIN'].str.lower().str.contains(search_term, na=False) |
            filtered_df['Registered_Office_Address'].str.lower().str.contains(search_term, na=False)
        )
        filtered_df = filtered_df[mask]
    
    return filtered_df

def main():
    """Main Streamlit application"""
    
    # Header
    st.markdown('<h1 class="main-header">🏢 Company Data Explorer</h1>', unsafe_allow_html=True)
    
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
    
    # Initialize session state for filters
    if 'filters' not in st.session_state:
        st.session_state.filters = {}
    
    # Filter 1: Company Type
    st.sidebar.markdown("### 1. Company Type")
    company_type = st.sidebar.selectbox(
        "Select Company Type",
        options=['All'] + filter_options['company_types'],
        key='company_type'
    )
    st.session_state.filters['company_type'] = company_type
    
    # Filter 2: Status
    st.sidebar.markdown("### 2. Status")
    status = st.sidebar.selectbox(
        "Select Company Status",
        options=['All'] + filter_options['statuses'],
        key='status'
    )
    st.session_state.filters['status'] = status
    
    # Filter 3: ROC City
    st.sidebar.markdown("### 3. ROC (Registrar of Companies)")
    roc_city = st.sidebar.selectbox(
        "Select ROC City",
        options=['All'] + filter_options['roc_codes'],
        key='roc_city'
    )
    st.session_state.filters['roc_city'] = roc_city
    
    # Filter 4: National Industrial Classification
    st.sidebar.markdown("### 4. National Industrial Classification")
    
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
    
    # Search functionality
    st.sidebar.markdown("### 🔍 Search")
    search_term = st.sidebar.text_input(
        "Search by Company Name, CIN, or Address",
        key='search_term'
    )
    st.session_state.filters['search_term'] = search_term
    
    # Apply filters
    filtered_df = filter_companies(df, st.session_state.filters)
    
    # Main content area
    st.markdown("## 📊 Data Overview")
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="Total Companies",
            value=f"{len(df):,}",
            delta=f"{len(filtered_df):,} filtered"
        )
    
    with col2:
        active_companies = len(df[df['CompanyStatus'] == 'Active'])
        st.metric(
            label="Active Companies",
            value=f"{active_companies:,}",
            delta=f"{len(filtered_df[filtered_df['CompanyStatus'] == 'Active']):,} filtered"
        )
    
    with col3:
        private_companies = len(df[df['CompanyClass'] == 'Private'])
        st.metric(
            label="Private Companies",
            value=f"{private_companies:,}",
            delta=f"{len(filtered_df[filtered_df['CompanyClass'] == 'Private']):,} filtered"
        )
    
    with col4:
        avg_capital = df['AuthorizedCapital'].mean()
        st.metric(
            label="Avg Authorized Capital",
            value=f"₹{avg_capital:,.0f}",
            delta=f"₹{filtered_df['AuthorizedCapital'].mean():,.0f} filtered"
        )
    
    # Filtered Results
    st.markdown("## 📋 Filtered Results")
    
    if len(filtered_df) > 0:
        st.success(f"Found {len(filtered_df):,} companies matching your criteria!")
        
        # Display options
        display_col1, display_col2, display_col3 = st.columns([2, 1, 1])
        
        with display_col1:
            show_columns = st.multiselect(
                "Select columns to display",
                options=df.columns.tolist(),
                default=['CompanyName', 'CompanyClass', 'CompanyStatus', 'CompanyIndustrialClassification', 'AuthorizedCapital', 'CompanyROCcode']
            )
        
        with display_col2:
            results_per_page = st.selectbox(
                "Results per page",
                options=[10, 25, 50, 100],
                index=1
            )
        
        with display_col3:
            if st.button("🔄 Refresh Results"):
                st.rerun()
        
        # Pagination
        total_pages = (len(filtered_df) - 1) // results_per_page + 1
        page = st.selectbox("Page", range(1, total_pages + 1))
        
        start_idx = (page - 1) * results_per_page
        end_idx = start_idx + results_per_page
        
        # Add ordering options
        st.markdown("### 🔄 Ordering Options")
        col_sort1, col_sort2 = st.columns(2)
        
        with col_sort1:
            sort_column = st.selectbox(
                "Sort by Column:",
                options=['CompanyName', 'CompanyClass', 'CompanyStatus', 'AuthorizedCapital', 'CompanyROCcode'],
                index=0,
                key='sort_column'
            )
        
        with col_sort2:
            sort_order = st.selectbox(
                "Sort Order:",
                options=['Ascending', 'Descending'],
                index=0,
                key='sort_order'
            )
        
        # Apply sorting to filtered data
        ascending = sort_order == 'Ascending'
        if sort_column in filtered_df.columns:
            filtered_df_sorted = filtered_df.sort_values(by=sort_column, ascending=ascending)
        else:
            filtered_df_sorted = filtered_df
        
        # Display filtered data with serial numbers
        display_df = filtered_df_sorted.iloc[start_idx:end_idx][show_columns].copy()
        
        # Add serial number column starting from the current page
        display_df.insert(0, 'S.No.', range(start_idx + 1, end_idx + 1))
        
        st.dataframe(
            display_df,
            width="stretch",
            height=400,
            column_config={
                "S.No.": st.column_config.NumberColumn(
                    "S.No.",
                    width=1  # Reduce width of serial number column to minimum 1 pixel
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
        
        # Download buttons
        st.markdown("### 💾 Download Files")
        
        col1, col2 = st.columns(2)
        
        with col1:
            csv_data = filtered_df.to_csv(index=False)
            st.download_button(
                label="📄 Download CSV",
                data=csv_data,
                file_name=f"filtered_companies_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
        
        with col2:
            # For Excel download, we'll use a simple approach
            st.info("Excel download requires additional setup. Use the Export to Excel button above.")
    
    else:
        st.warning("No companies found matching your criteria. Please adjust your filters.")
    
    # Footer
    st.markdown("---")
    st.markdown("### ℹ️ About This Application")
    st.info("""
    This application allows you to filter and explore company data based on:
    - **Company Type**: Private Limited, Public Limited, etc.
    - **Status**: Active, Strike Off, etc.
    - **ROC**: Registrar of Companies by city
    - **Industry Classification**: Manufacturing, Hotels & Restaurants, etc.
    - **Search**: By company name, CIN, or address
    
    Use the sidebar filters to narrow down your search and export the results.
    """)

if __name__ == "__main__":
    main()
