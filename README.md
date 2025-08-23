# Google Sheets Manager

A Python script that allows you to read and write to Google Sheets using the Google Sheets API.

## Features

- ✅ Read data from Google Sheets
- ✅ Write data to Google Sheets
- ✅ Append data to existing sheets
- ✅ Create new spreadsheets
- ✅ Get spreadsheet information
- ✅ OAuth 2.0 authentication
- ✅ Automatic token management

## Setup Instructions

### 1. Prerequisites

- Python 3.7 or higher
- A Google account
- Google Cloud Console access

### 2. Install Dependencies

The project uses a virtual environment. To set it up:

```bash
# Activate the virtual environment
source venv/bin/activate

# Install dependencies (already done, but you can reinstall if needed)
pip install -r requirements.txt
```

### 3. Google Cloud Console Setup

#### Step 1: Access Google Cloud Console

1. **Go to Google Cloud Console**
   - Visit [https://console.cloud.google.com/](https://console.cloud.google.com/)
   - Sign in with your Google account
   - If you don't have a Google account, create one first

#### Step 2: Create a New Project

1. **Create Project**
   - Click on the project dropdown at the top of the page (it may show "Select a project")
   - Click "New Project"
   - Enter a project name (e.g., "Google Sheets Manager")
   - Optionally, add a project description
   - Click "Create"
   - Wait for the project to be created (this may take a few seconds)

2. **Select Your Project**
   - Once created, make sure your new project is selected in the dropdown
   - You should see your project name at the top of the page

#### Step 3: Enable the Google Sheets API

1. **Navigate to API Library**
   - In the left sidebar, click on "APIs & Services"
   - Click "Library"

2. **Find and Enable Google Sheets API**
   - In the search bar, type "Google Sheets API"
   - Click on "Google Sheets API" from the search results
   - Click the "Enable" button
   - Wait for the API to be enabled (you'll see a green checkmark)

#### Step 4: Configure OAuth Consent Screen

1. **Access OAuth Consent Screen**
   - In the left sidebar, go to "APIs & Services" > "OAuth consent screen"
   - Choose "External" user type (unless you have a Google Workspace organization)
   - Click "Create"

2. **Fill in Required Information**
   - **App name**: Enter a name (e.g., "Google Sheets Manager")
   - **User support email**: Enter your email address
   - **Developer contact information**: Enter your email address
   - **App domain**: You can leave this blank for now
   - Click "Save and Continue"

3. **Add Scopes**
   - Click "Add or Remove Scopes"
   - Search for and select "Google Sheets API"
   - Make sure it shows the scope: `https://www.googleapis.com/auth/spreadsheets`
   - Click "Update"
   - Click "Save and Continue"

4. **Add Test Users** (Optional for personal use)
   - Add your email address as a test user
   - Click "Save and Continue"
   - Click "Back to Dashboard"

#### Step 5: Create OAuth 2.0 Credentials

1. **Access Credentials Page**
   - In the left sidebar, go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" at the top
   - Select "OAuth 2.0 Client ID"

2. **Configure OAuth Client**
   - **Application type**: Choose "Desktop application"
   - **Name**: Enter a name (e.g., "Google Sheets Manager Desktop")
   - Click "Create"

3. **Download Credentials**
   - After creation, you'll see a popup with your client ID and client secret
   - Click "Download JSON" button
   - Save the downloaded file as `credentials.json` in this project directory
   - **Important**: Keep this file secure and never share it publicly

#### Step 6: Verify Setup

1. **Check File Location**
   - Make sure `credentials.json` is in the same directory as `google_sheets_manager.py`
   - The file should contain JSON with fields like `client_id`, `client_secret`, `project_id`, etc.

2. **File Structure Should Look Like:**

   ```
   go-app/
   ├── credentials.json        ← Your downloaded credentials file
   ├── google_sheets_manager.py
   ├── requirements.txt
   └── ...
   ```

### 4. Verify Your Setup (Optional but Recommended)

Before running the main script, you can verify that everything is set up correctly:

```bash
# Make sure your virtual environment is activated
source venv/bin/activate

# Run the verification script
python verify_setup.py
```

This will check:

- ✅ If `credentials.json` exists and is valid
- ✅ If your virtual environment is activated
- ✅ If all required packages are installed
- ✅ If all project files are present

### 5. Run the Script

```bash
# Make sure your virtual environment is activated
source venv/bin/activate

# Run the main script
python google_sheets_manager.py
```

On first run, the script will:

1. Open a browser window for OAuth authentication
2. Ask you to sign in to your Google account
3. Request permission to access your Google Sheets
4. Save the authentication token for future use

## Usage Examples

### Basic Usage

```python
from google_sheets_manager import GoogleSheetsManager

# Initialize the manager
sheets_manager = GoogleSheetsManager()

# Create a new spreadsheet
spreadsheet_id = sheets_manager.create_sheet("My New Spreadsheet")

# Write data
data = [
    ['Name', 'Age', 'City'],
    ['John Doe', 30, 'New York'],
    ['Jane Smith', 25, 'Los Angeles']
]
sheets_manager.write_sheet(spreadsheet_id, 'Sheet1!A1', data)

# Read data
read_data = sheets_manager.read_sheet(spreadsheet_id, 'Sheet1!A1:C3')
print(read_data)
```

### Inventory Management (Modular Usage)

```python
from inventory_module import InventoryReader

# Create inventory reader
reader = InventoryReader()

# Read inventory data
headers, data = reader.read_inventory_tab("Inventory")

# Display data
reader.display_data(max_rows=10)

# Analyze inventory
analysis = reader.analyze_inventory()

# Search for specific items
harin_items = reader.search_by_name("harin")

# Get low stock items
low_stock = reader.get_low_stock_items(threshold=5)
```

### Quick Inventory Check

```python
from inventory_module import read_inventory, analyze_inventory_data

# Quick read and analyze
headers, data = read_inventory()
analysis = analyze_inventory_data(headers, data)
```

### Working with Existing Spreadsheets

To work with an existing spreadsheet, you need its ID. You can find this in the URL:


https://docs.google.com/spreadsheets/d/SPREADSHEET_ID/edit
```

```python
# Use an existing spreadsheet
existing_spreadsheet_id = "https://docs.google.com/spreadsheets/d/1kE4zkiUdzO11DXVwTsRRDs4AFuuHYoCOVwprtpyL9FQ/edit?gid=0#gid=0"

# Read data
data = sheets_manager.read_sheet(existing_spreadsheet_id, 'Sheet1!A1:D10')

# Append new data
new_data = [['New Person', 35, 'Chicago']]
sheets_manager.append_to_sheet(existing_spreadsheet_id, 'Sheet1!A:A', new_data)
```

## API Reference

### GoogleSheetsManager Class

#### Methods

- `__init__(credentials_file='credentials.json')`: Initialize the manager
- `read_sheet(spreadsheet_id, range_name)`: Read data from a sheet
- `write_sheet(spreadsheet_id, range_name, values)`: Write data to a sheet
- `append_to_sheet(spreadsheet_id, range_name, values)`: Append data to a sheet
- `create_sheet(title)`: Create a new spreadsheet
- `get_sheet_info(spreadsheet_id)`: Get information about a spreadsheet

#### Parameters

- `spreadsheet_id` (str): The ID of the Google Spreadsheet
- `range_name` (str): The range to read/write (e.g., 'Sheet1!A1:D10')
- `values` (List[List[Any]]): 2D array of data to write
- `title` (str): Title for new spreadsheets

## File Structure

```
go-app/
├── venv/                    # Virtual environment
├── google_sheets_manager.py # Core Google Sheets API manager
├── inventory_module.py      # Inventory management module
├── main.py                  # Main application script
├── simple_example.py        # Simple usage example
├── example_usage.py         # Comprehensive example script
├── test_existing_spreadsheet.py # Test script for specific spreadsheet
├── read_inventory.py        # Original inventory reader (legacy)
├── verify_setup.py          # Setup verification script
├── requirements.txt         # Python dependencies
├── README.md               # This file
├── credentials.json        # Google OAuth credentials (you need to add this)
└── token.json             # Authentication token (created automatically)
```

## Troubleshooting

### Common Issues

1. **"Credentials file not found"**
   - Make sure you've downloaded `credentials.json` from Google Cloud Console
   - Place it in the same directory as the script
   - Verify the file name is exactly `credentials.json` (not `credentials.json.json`)

2. **"Permission denied" or "Access blocked"**
   - Make sure you've enabled the Google Sheets API in Google Cloud Console
   - Check that your OAuth consent screen is configured
   - Ensure you've added yourself as a test user in the OAuth consent screen
   - Try deleting `token.json` and re-authenticating

3. **"OAuth consent screen not configured"**
   - Go back to Google Cloud Console > APIs & Services > OAuth consent screen
   - Complete the OAuth consent screen setup (all required fields)
   - Add your email as a test user if using external user type

4. **"Invalid spreadsheet ID"**
   - Verify the spreadsheet ID from the URL
   - Make sure the spreadsheet is shared with your Google account
   - Check that the spreadsheet ID doesn't have extra characters

5. **"Token expired"**
   - Delete `token.json` and run the script again
   - Re-authenticate when prompted
   - This is normal behavior and will happen periodically

6. **"Quota exceeded"**
   - Google Sheets API has usage limits
   - Wait a while before making more requests
   - Consider implementing rate limiting in your code

7. **"Browser authentication fails"**
   - Make sure you're using a modern browser
   - Check that pop-ups aren't blocked
   - Try running the script again

### Getting Help

If you encounter issues:

1. Check the error messages in the console
2. Verify your Google Cloud Console setup
3. Ensure your virtual environment is activated
4. Make sure all dependencies are installed

## Quick Start Guide

If you want to get up and running quickly:

1. **Download credentials.json** from Google Cloud Console (see detailed instructions above)
2. **Place credentials.json** in this project directory
3. **Activate virtual environment**: `source venv/bin/activate`
4. **Verify setup**: `python verify_setup.py`
5. **Run the script**: `python google_sheets_manager.py`
6. **Follow browser authentication** when prompted

That's it! The script will create a test spreadsheet and demonstrate all the features.

## Security Notes

- Keep your `credentials.json` file secure and don't share it
- The `token.json` file contains sensitive authentication data
- Add both files to `.gitignore` if using version control
- Never commit credentials to public repositories

## License

This project is open source and available under the MIT License.
