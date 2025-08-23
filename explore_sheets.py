#!/usr/bin/env python3
"""
Script to explore all sheets in the spreadsheet and understand data structure
"""

from google_sheets_manager import GoogleSheetsManager


def explore_spreadsheet():
    """Explore all sheets in the spreadsheet"""
    
    spreadsheet_id = "1kE4zkiUdzO11DXVwTsRRDs4AFuuHYoCOVwprtpyL9FQ"
    
    try:
        # Initialize the manager
        sheets_manager = GoogleSheetsManager()
        print("✅ Successfully authenticated!")
        
        # Get spreadsheet info
        print(f"\n📊 Exploring spreadsheet: {spreadsheet_id}")
        info = sheets_manager.get_sheet_info(spreadsheet_id)
        
        if info:
            print(f"📋 Spreadsheet Title: {info['title']}")
            print(f"📄 Available Sheets: {info['sheets']}")
            
            # Explore each sheet
            for sheet_name in info['sheets']:
                print(f"\n🔍 Exploring sheet: '{sheet_name}'")
                print("-" * 50)
                
                # Read the first few rows to understand structure
                data = sheets_manager.read_sheet(spreadsheet_id, f'{sheet_name}!A1:Z20')
                
                if data:
                    print(f"📊 Found {len(data)} rows")
                    print(f"📋 Headers: {data[0] if data else 'No data'}")
                    
                    # Show first few rows
                    for i, row in enumerate(data[:5], 1):
                        print(f"  Row {i}: {row}")
                    
                    if len(data) > 5:
                        print(f"  ... and {len(data) - 5} more rows")
                else:
                    print("❌ No data found in this sheet")
        
        return info
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


if __name__ == '__main__':
    explore_spreadsheet()
