# Company Data Explorer

A Streamlit web application for exploring and analyzing company data from the Ministry of Corporate Affairs (MCA) database. This application allows users to filter, search, and visualize company information with an intuitive interface.

## Features

- **Comprehensive Data Filtering**: Filter companies by type, status, ROC (Registrar of Companies), state, and industry classification
- **Advanced Search**: Search by company name, CIN (Corporate Identification Number), or registered office address
- **Detailed Company View**: View comprehensive information about individual companies when searching
- **Data Visualization**: Interactive charts showing company status distribution, top industries, capital distribution, and ROC codes
- **Export Functionality**: Export filtered data to Excel, CSV, or summary formats
- **Web Scraping**: Enhanced scraper to gather additional company information from the web
- **Responsive Design**: Works well on different screen sizes with a clean, modern interface

## Installation

1. Clone or download this repository
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Ensure you have the company data file (`Data.csv`) in the correct location (by default, it looks for `C:\Users\Dell\Downloads\Data.csv`)

## Usage

### Main Application
Run the main Streamlit application with:
```bash
streamlit run streamlit_app.py
```

### Enhanced Web Scraper
Run the enhanced web scraper with:
```bash
python enhanced_scraper.py
```

### Main Interface

- **Search**: Use the search bar at the top to find companies by name, CIN, or address
- **Filters**: Use the sidebar to apply filters by:
  - Company Type (Private, Public, LLP, etc.)
  - Company Status (Active, Strike Off, etc.)
  - ROC City (Registrar of Companies location)
  - Industry Classification (Manufacturing, Hotels & Restaurants, etc.)

### Detailed Company View

When you search for a specific company and get exactly one result, you'll see detailed information organized into three sections:

1. **Description of Company**: Basic identifying information
2. **Basic Information**: Registration details, capital information, and status
3. **Contact Details**: Registered office address and ROC information

### Data Export

The application provides three export options:
- **Export to Excel**: Full filtered dataset in Excel format
- **Export to CSV**: Full filtered dataset in CSV format
- **Export Summary**: Statistical summary of the filtered data

## Project Structure

- `streamlit_app.py`: Main application file with full features
- `simple_streamlit_app.py`: Simplified version of the application
- `minimal_streamlit_app.py`: Minimal implementation for basic exploration
- `main.py`: Data processing and analysis scripts
- `enhanced_scraper.py`: Web scraping functionality for gathering additional company data
- `requirements.txt`: List of Python dependencies
- `README.md`: This file

## Data Requirements

The application expects a CSV file with the following key columns:
- `CompanyName`: Name of the company
- `CIN`: Corporate Identification Number (used for deduplication)
- `CompanyClass`: Type of company (Private, Public, etc.)
- `CompanyStatus`: Current status (Active, Strike Off, etc.)
- `CompanyROCcode`: Registrar of Companies code
- `CompanyStateCode`: State where the company is registered
- `CompanyIndustrialClassification`: Industry classification
- `AuthorizedCapital`: Authorized capital amount
- `PaidupCapital`: Paid-up capital amount
- `Registered_Office_Address`: Registered office address

## Dependencies

- Python 3.7+
- Streamlit
- Pandas
- Matplotlib (for visualizations)
- OpenPyXL (for Excel export)
- PyArrow (for data processing)
- Requests (for web scraping)
- BeautifulSoup4 (for web scraping)

See `requirements.txt` for specific versions.

## Customization

You can customize the application by modifying:
- **Data Source**: Update the file path in the `load_data()` function
- **Filters**: Modify the `get_filter_options()` function to change available filter options
- **Visualizations**: Update the `create_visualizations()` function to add or modify charts
- **Styling**: Modify the CSS in the `st.markdown()` call to change the appearance
- **Web Scraping**: Modify the `enhanced_scraper.py` file to change scraping behavior

## Troubleshooting

### Data Loading Issues
If you encounter data loading errors:
1. Ensure the CSV file exists at the specified path
2. Check that the file has the required columns
3. Verify the file encoding is compatible

### Missing Dependencies
If you see import errors:
```bash
pip install -r requirements.txt
```

### Web Scraping Issues
If the web scraper is not working:
1. Ensure you have an internet connection
2. Check that requests and beautifulsoup4 are installed
3. Some websites may block scraping - this is normal and expected

### Performance Issues
For large datasets:
- The application uses `@st.cache_data` to cache loaded data
- Consider filtering data before loading if performance is still an issue

## License

This project is open source and available under the MIT License.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.