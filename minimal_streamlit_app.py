import streamlit as st
import pandas as pd
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Company Data Explorer",
    page_icon="🏢",
    layout="wide"
)

# --- Helper Functions ---
@st.cache_data
def load_data():
    """Loads the company data from the Excel file."""
    file_path = "filtered_companies_analysis.xlsx"
    try:
        df = pd.read_excel(file_path, low_memory=False)
        # Clean column names (remove leading/trailing spaces)
        df.columns = df.columns.str.strip()
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        st.info("Please ensure 'filtered_companies_analysis.xlsx' is in the specified path.")
        return pd.DataFrame()  # Return empty DataFrame on error

def filter_companies(df, company_type, status, roc_city, nic_manufacturing_type, nic_hotels_restaurants):
    """
    Filters the DataFrame based on user selections.
    """
    filtered_df = df.copy()

    if company_type != "All":
        filtered_df = filtered_df[filtered_df['CompanyClass'].str.contains(company_type, case=False, na=False)]

    if status != "All":
        filtered_df = filtered_df[filtered_df['CompanyStatus'].str.contains(status, case=False, na=False)]

    if roc_city != "All":
        filtered_df = filtered_df[filtered_df['CompanyROCcode'].str.contains(roc_city, case=False, na=False)]

    if nic_manufacturing_type != "All":
        filtered_df = filtered_df[filtered_df['CompanyIndustrialClassification'].str.contains(nic_manufacturing_type, case=False, na=False)]

    if nic_hotels_restaurants:
        hotel_keywords = ['hotel', 'restaurant', 'hospitality', 'catering', 'food service']
        mask = filtered_df['CompanyIndustrialClassification'].str.contains('|'.join(hotel_keywords), case=False, na=False)
        filtered_df = filtered_df[mask]

    return filtered_df

def display_data_table(df):
    """Display data in a simple table format without st.dataframe"""
    if df.empty:
        st.info("No data to display.")
        return
    
    # Show first 100 rows to avoid overwhelming the interface
    display_df = df.head(100)
    
    # Add serial number column
    display_df = display_df.copy()
    display_df.insert(0, 'S.No.', range(1, len(display_df) + 1))
    
    st.write(f"Showing {len(display_df)} of {len(df)} companies")
    
    # Convert to HTML table
    html_table = display_df.to_html(escape=False, index=False, classes='table table-striped')
    
    # Add some basic styling
    styled_html = f"""
    <style>
    .table {{
        width: 100%;
        border-collapse: collapse;
        margin: 1rem 0;
    }}
    .table th, .table td {{
        border: 1px solid #ddd;
        padding: 8px;
        text-align: left;
    }}
    .table th {{
        background-color: #f2f2f2;
        font-weight: bold;
    }}
    .table tr:nth-child(even) {{
        background-color: #f9f9f9;
    }}
    .table tr:hover {{
        background-color: #f5f5f5;
    }}
    </style>
    {html_table}
    """
    
    st.markdown(styled_html, unsafe_allow_html=True)

def main():
    """Main Streamlit application"""
    
    # Header
    st.title("🏢 Company Data Explorer")
    st.markdown("Filter and analyze company data based on various criteria.")
    
    # Load data
    df = load_data()
    
    if df.empty:
        st.warning("No data loaded. Please check the file path and content.")
        return
    
    # Sidebar filters
    st.sidebar.header("Filter Options")
    
    # 1. Company Type
    company_types = ["All"] + df['CompanyClass'].dropna().unique().tolist()
    # Add LLP option if not already present
    if "LLP" not in company_types:
        company_types.append("LLP")
    selected_company_type = st.sidebar.selectbox(
        "Company Type", 
        company_types, 
        index=company_types.index("Private") if "Private" in company_types else 0
    )
    
    # 2. Status
    company_statuses = ["All"] + df['CompanyStatus'].dropna().unique().tolist()
    selected_status = st.sidebar.selectbox(
        "Status", 
        company_statuses, 
        index=company_statuses.index("Active") if "Active" in company_statuses else 0
    )
    
    # 3. ROC City
    roc_cities = ["All"] + df['CompanyROCcode'].dropna().unique().tolist()
    selected_roc_city = st.sidebar.selectbox(
        "ROC City", 
        roc_cities, 
        index=roc_cities.index("ROC Mumbai") if "ROC Mumbai" in roc_cities else 0
    )
    
    # 4. National Industrial Classification
    st.sidebar.subheader("National Industrial Classification")
    nic_options = ["All", "Manufacturing", "Hotels and Restaurants"]
    selected_nic_category = st.sidebar.radio("Select NIC Category", nic_options)
    
    selected_nic_manufacturing_type = "All"
    selected_nic_hotels_restaurants = False
    
    if selected_nic_category == "Manufacturing":
        manufacturing_classifications = ["All Manufacturing"] + df[df['CompanyIndustrialClassification'].str.contains('manufacturing|manufacture', case=False, na=False)]['CompanyIndustrialClassification'].dropna().unique().tolist()
        selected_nic_manufacturing_type = st.sidebar.selectbox("Manufacturing Industry Type", manufacturing_classifications)
    elif selected_nic_category == "Hotels and Restaurants":
        selected_nic_hotels_restaurants = st.sidebar.checkbox("Include Hotels and Restaurants", value=True)
    
    # Apply filters
    filtered_df = filter_companies(
        df,
        selected_company_type,
        selected_status,
        selected_roc_city,
        selected_nic_manufacturing_type if selected_nic_category == "Manufacturing" else "All",
        selected_nic_hotels_restaurants
    )
    
    # Display results
    st.subheader("Filtered Companies")
    st.write(f"Found {len(filtered_df)} companies matching your criteria.")
    
    if not filtered_df.empty:
        # Display data table
        display_data_table(filtered_df)
        
        # Download button
        csv_data = filtered_df.to_csv(index=False)
        st.download_button(
            label="Download Filtered Data as CSV",
            data=csv_data.encode('utf-8'),
            file_name=f"filtered_companies_{datetime.now().strftime('%Y%m%d')}.csv",
            mime="text/csv",
        )
    else:
        st.info("No companies found matching the selected filters.")
    
    # Show some basic statistics
    st.subheader("Data Statistics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Companies", len(df))
    
    with col2:
        st.metric("Filtered Results", len(filtered_df))
    
    with col3:
        active_count = len(df[df['CompanyStatus'].str.contains('Active', case=False, na=False)])
        st.metric("Active Companies", active_count)
    
    with col4:
        private_count = len(df[df['CompanyClass'].str.contains('Private', case=False, na=False)])
        st.metric("Private Companies", private_count)

if __name__ == "__main__":
    main()