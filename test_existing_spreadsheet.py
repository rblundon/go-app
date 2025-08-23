#!/usr/bin/env python3
"""
Test script to work with the specific spreadsheet provided by the user
"""

from google_sheets_manager import GoogleSheetsManager


def test_existing_spreadsheet():
    """Test operations on the existing spreadsheet"""
    
    # Extract spreadsheet ID from the URL
    # URL: https://docs.google.com/spreadsheets/d/1kE4zkiUdzO11DXVwTsRRDs4AFuuHYoCOVwprtpyL9FQ/edit?gid=0#gid=0
    spreadsheet_id = "1kE4zkiUdzO11DXVwTsRRDs4AFuuHYoCOVwprtpyL9FQ"
    
    print("🚀 Testing with existing spreadsheet...")
    print(f"📊 Spreadsheet ID: {spreadsheet_id}")
    print(f"🔗 URL: https://docs.google.com/spreadsheets/d/{spreadsheet_id}")
    
    try:
        # Initialize the manager
        sheets_manager = GoogleSheetsManager()
        print("✅ Successfully authenticated!")
        
        # Get sheet information
        print("\n📋 Getting sheet information...")
        info = sheets_manager.get_sheet_info(spreadsheet_id)
        
        if info:
            print(f"📋 Sheet Title: {info['title']}")
            print(f"📄 Sheets: {', '.join(info['sheets'])}")
            print(f"🆔 Spreadsheet ID: {info['spreadsheetId']}")
        else:
            print("❌ Could not get sheet information")
            return
        
        # Read existing data
        print("\n📖 Reading existing data...")
        data = sheets_manager.read_sheet(spreadsheet_id, 'Sheet1!A1:Z100')
        
        if data:
            print(f"📊 Found {len(data)} rows of data:")
            for i, row in enumerate(data[:10], 1):  # Show first 10 rows
                print(f"  Row {i}: {row}")
            
            if len(data) > 10:
                print(f"  ... and {len(data) - 10} more rows")
        else:
            print("📝 Sheet appears to be empty")
        
        # Add some test data
        print("\n✍️ Adding test data...")
        test_data = [
            ['Test Entry', 'Python Script', '2024-01-01', 'Automated'],
            ['Another Entry', 'Google Sheets API', '2024-01-02', 'Manual']
        ]
        
        success = sheets_manager.append_to_sheet(spreadsheet_id, 'Sheet1!A:A', test_data)
        
        if success:
            print("✅ Test data added successfully!")
            
            # Read the updated data
            print("\n📖 Reading updated data...")
            updated_data = sheets_manager.read_sheet(spreadsheet_id, 'Sheet1!A1:Z100')
            
            if updated_data:
                print(f"📊 Now have {len(updated_data)} rows of data:")
                for i, row in enumerate(updated_data[-5:], len(updated_data)-4):  # Show last 5 rows
                    print(f"  Row {i}: {row}")
        else:
            print("❌ Failed to add test data")
        
        print(f"\n🎉 Test completed! View your spreadsheet at:")
        print(f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}")
        
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == '__main__':
    test_existing_spreadsheet()
