#!/usr/bin/env python3
"""
Inventory Module - A module for reading and analyzing inventory data from Google Sheets
"""

from google_sheets_manager import GoogleSheetsManager
from typing import List, Tuple, Optional, Dict, Any


class InventoryReader:
    """A class to read and analyze inventory data from Google Sheets"""
    
    def __init__(self, spreadsheet_id: str = "1kE4zkiUdzO11DXVwTsRRDs4AFuuHYoCOVwprtpyL9FQ"):
        """
        Initialize the InventoryReader
        
        Args:
            spreadsheet_id (str): The ID of the Google Spreadsheet
        """
        self.spreadsheet_id = spreadsheet_id
        self.sheets_manager = None
        self.headers = None
        self.inventory_data = None
    
    def authenticate(self) -> bool:
        """
        Authenticate with Google Sheets API
        
        Returns:
            bool: True if authentication successful, False otherwise
        """
        try:
            self.sheets_manager = GoogleSheetsManager()
            return True
        except Exception as e:
            print(f"❌ Authentication failed: {e}")
            return False
    
    def read_inventory_tab(self, tab_name: str = "Inventory") -> Tuple[Optional[List[str]], Optional[List[List[Any]]]]:
        """
        Read the inventory tab and return data as arrays with headers
        
        Args:
            tab_name (str): Name of the tab to read (default: "Inventory")
            
        Returns:
            Tuple[Optional[List[str]], Optional[List[List[Any]]]]: (headers, data) or (None, None) if failed
        """
        if not self.sheets_manager:
            if not self.authenticate():
                return None, None
        
        try:
            print(f"📖 Reading '{tab_name}' tab from spreadsheet...")
            print(f"📊 Spreadsheet ID: {self.spreadsheet_id}")
            
            # Read the specified tab
            data = self.sheets_manager.read_sheet(self.spreadsheet_id, f'{tab_name}!A1:Z1000')
            
            if not data:
                print(f"❌ No data found in {tab_name} tab")
                return None, None
            
            print(f"📊 Found {len(data)} rows of data")
            
            # Separate headers and data
            self.headers = data[0]  # First row is headers
            self.inventory_data = data[1:]  # Rest of the rows are data
            
            print(f"📋 Headers: {self.headers}")
            print(f"📝 Data rows: {len(self.inventory_data)}")
            
            return self.headers, self.inventory_data
            
        except Exception as e:
            print(f"❌ Error reading inventory: {e}")
            return None, None
    
    def display_data(self, max_rows: int = 10) -> None:
        """
        Display the inventory data in a formatted table
        
        Args:
            max_rows (int): Maximum number of rows to display
        """
        if not self.headers or not self.inventory_data:
            print("❌ No data to display")
            return
        
        print("\n📊 Inventory Data:")
        print("-" * 80)
        
        # Print headers
        print(" | ".join(f"{header:<15}" for header in self.headers))
        print("-" * 80)
        
        # Print data rows
        for i, row in enumerate(self.inventory_data[:max_rows], 1):
            # Pad each cell to 15 characters for alignment
            formatted_row = " | ".join(f"{str(cell):<15}" for cell in row)
            print(f"{formatted_row}")
        
        if len(self.inventory_data) > max_rows:
            print(f"... and {len(self.inventory_data) - max_rows} more rows")
        
        print("-" * 80)
    
    def analyze_inventory(self) -> Dict[str, Any]:
        """
        Analyze the inventory data and return statistics
        
        Returns:
            Dict[str, Any]: Analysis results
        """
        if not self.headers or not self.inventory_data:
            print("❌ No data to analyze")
            return {}
        
        print("\n📈 Inventory Analysis:")
        print("=" * 50)
        
        analysis = {
            'total_items': len(self.inventory_data),
            'total_quantity': 0,
            'categories': {},
            'sets': {},
            'names': {}
        }
        
        # Find column indices for common fields
        header_dict = {header.lower(): i for i, header in enumerate(self.headers)}
        
        # Count total items
        print(f"📦 Total items: {analysis['total_items']}")
        
        # If there's a quantity column, sum it up
        quantity_col = None
        for key in ['quantity', 'qty', 'amount', 'count', 'quantity_on_hand']:
            if key in header_dict:
                quantity_col = header_dict[key]
                break
        
        if quantity_col is not None:
            try:
                total_quantity = sum(
                    float(row[quantity_col]) if row[quantity_col] and str(row[quantity_col]).replace('.', '').isdigit() else 0 
                    for row in self.inventory_data
                )
                analysis['total_quantity'] = total_quantity
                print(f"📊 Total quantity: {total_quantity}")
            except (ValueError, IndexError):
                print("📊 Could not calculate total quantity")
        
        # Analyze categories/sets/names
        for row in self.inventory_data:
            # Analyze sets
            if 'set' in header_dict and len(row) > header_dict['set'] and row[header_dict['set']]:
                set_name = str(row[header_dict['set']])
                analysis['sets'][set_name] = analysis['sets'].get(set_name, 0) + 1
            
            # Analyze names
            if 'name' in header_dict and len(row) > header_dict['name'] and row[header_dict['name']]:
                name = str(row[header_dict['name']])
                analysis['names'][name] = analysis['names'].get(name, 0) + 1
        
        # Display set distribution
        if analysis['sets']:
            print(f"\n📂 Sets ({len(analysis['sets'])} total):")
            for set_name, count in sorted(analysis['sets'].items()):
                print(f"  {set_name}: {count} items")
        
        # Display name distribution
        if analysis['names']:
            print(f"\n👤 Names ({len(analysis['names'])} total):")
            for name, count in sorted(analysis['names'].items()):
                print(f"  {name}: {count} items")
        
        return analysis
    
    def get_data(self) -> Tuple[Optional[List[str]], Optional[List[List[Any]]]]:
        """
        Get the current headers and data
        
        Returns:
            Tuple[Optional[List[str]], Optional[List[List[Any]]]]: (headers, data)
        """
        return self.headers, self.inventory_data
    
    def search_by_name(self, name: str) -> List[List[Any]]:
        """
        Search for items by name
        
        Args:
            name (str): Name to search for
            
        Returns:
            List[List[Any]]: Matching rows
        """
        if not self.headers or not self.inventory_data:
            return []
        
        header_dict = {header.lower(): i for i, header in enumerate(self.headers)}
        name_col = header_dict.get('name')
        
        if name_col is None:
            return []
        
        matches = []
        for row in self.inventory_data:
            if len(row) > name_col and str(row[name_col]).lower() == name.lower():
                matches.append(row)
        
        return matches
    
    def get_low_stock_items(self, threshold: int = 5) -> List[List[Any]]:
        """
        Get items with low stock (below threshold)
        
        Args:
            threshold (int): Quantity threshold for low stock
            
        Returns:
            List[List[Any]]: Items with low stock
        """
        if not self.headers or not self.inventory_data:
            return []
        
        header_dict = {header.lower(): i for i, header in enumerate(self.headers)}
        quantity_col = None
        
        for key in ['quantity', 'qty', 'amount', 'count', 'quantity_on_hand']:
            if key in header_dict:
                quantity_col = header_dict[key]
                break
        
        if quantity_col is None:
            return []
        
        low_stock = []
        for row in self.inventory_data:
            try:
                if len(row) > quantity_col and row[quantity_col]:
                    quantity = float(row[quantity_col])
                    if quantity < threshold:
                        low_stock.append(row)
            except (ValueError, IndexError):
                continue
        
        return low_stock


# Convenience functions for easy use
def read_inventory(spreadsheet_id: str = "1kE4zkiUdzO11DXVwTsRRDs4AFuuHYoCOVwprtpyL9FQ", 
                   tab_name: str = "Inventory") -> Tuple[Optional[List[str]], Optional[List[List[Any]]]]:
    """
    Convenience function to quickly read inventory data
    
    Args:
        spreadsheet_id (str): The ID of the Google Spreadsheet
        tab_name (str): Name of the tab to read
        
    Returns:
        Tuple[Optional[List[str]], Optional[List[List[Any]]]]: (headers, data) or (None, None) if failed
    """
    reader = InventoryReader(spreadsheet_id)
    return reader.read_inventory_tab(tab_name)


def analyze_inventory_data(headers: List[str], data: List[List[Any]]) -> Dict[str, Any]:
    """
    Convenience function to analyze inventory data
    
    Args:
        headers (List[str]): Column headers
        data (List[List[Any]]): Inventory data
        
    Returns:
        Dict[str, Any]: Analysis results
    """
    reader = InventoryReader()
    reader.headers = headers
    reader.inventory_data = data
    return reader.analyze_inventory()
