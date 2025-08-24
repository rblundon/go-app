#!/usr/bin/env python3
"""
Google Sheets Manager - A Python script to read and write to Google Sheets
"""

import os
import json
from typing import List, Dict, Any, Optional
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


class GoogleSheetsManager:
    """A class to manage Google Sheets operations"""
    
    # If modifying these scopes, delete the file token.json.
    SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
    
    def __init__(self, credentials_file: str = 'credentials.json'):
        """
        Initialize the Google Sheets Manager
        
        Args:
            credentials_file (str): Path to the credentials JSON file
        """
        self.credentials_file = credentials_file
        self.service = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Google Sheets API"""
        creds = None
        
        # The file token.json stores the user's access and refresh tokens,
        # and is created automatically when the authorization flow completes
        # for the first time.
        if os.path.exists('token.json'):
            creds = Credentials.from_authorized_user_file('token.json', self.SCOPES)
        
        # If there are no (valid) credentials available, let the user log in.
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists(self.credentials_file):
                    raise FileNotFoundError(
                        f"Credentials file '{self.credentials_file}' not found. "
                        "Please download it from Google Cloud Console."
                    )
                
                # Load the credentials file to determine the application type
                with open(self.credentials_file, 'r') as f:
                    client_config = json.load(f)
                
                # Check if it's a web application or installed app
                if 'installed' in client_config:
                    # Desktop/Installed application
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_file, self.SCOPES
                    )
                    creds = flow.run_local_server(port=0)
                elif 'web' in client_config:
                    # Web application - use a local server for OAuth flow
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_file, self.SCOPES
                    )
                    creds = flow.run_local_server(port=0)
                elif 'redirect_uris' in client_config:
                    # Simplified web application format - wrap it properly
                    web_config = {'web': client_config}
                    flow = InstalledAppFlow.from_client_config(
                        web_config, self.SCOPES
                    )
                    creds = flow.run_local_server(port=0)
                else:
                    raise ValueError(
                        "Invalid credentials file. Must be for a web or installed application."
                    )
            
            # Save the credentials for the next run
            with open('token.json', 'w') as token:
                token.write(creds.to_json())
        
        self.service = build('sheets', 'v4', credentials=creds)
    
    def read_sheet(self, spreadsheet_id: str, range_name: str) -> List[List[Any]]:
        """
        Read data from a Google Sheet
        
        Args:
            spreadsheet_id (str): The ID of the spreadsheet
            range_name (str): The range to read (e.g., 'Sheet1!A1:D10')
        
        Returns:
            List[List[Any]]: The data from the sheet
        """
        try:
            result = self.service.spreadsheets().values().get(
                spreadsheetId=spreadsheet_id,
                range=range_name
            ).execute()
            
            values = result.get('values', [])
            
            if not values:
                print('No data found.')
                return []
            
            print(f'Found {len(values)} rows of data.')
            return values
            
        except HttpError as error:
            print(f'An error occurred: {error}')
            return []
    
    def write_sheet(self, spreadsheet_id: str, range_name: str, values: List[List[Any]]) -> bool:
        """
        Write data to a Google Sheet
        
        Args:
            spreadsheet_id (str): The ID of the spreadsheet
            range_name (str): The range to write to (e.g., 'Sheet1!A1')
            values (List[List[Any]]): The data to write
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            body = {
                'values': values
            }
            
            result = self.service.spreadsheets().values().update(
                spreadsheetId=spreadsheet_id,
                range=range_name,
                valueInputOption='RAW',
                body=body
            ).execute()
            
            print(f'{result.get("updatedCells")} cells updated.')
            return True
            
        except HttpError as error:
            print(f'An error occurred: {error}')
            return False
    
    def append_to_sheet(self, spreadsheet_id: str, range_name: str, values: List[List[Any]]) -> bool:
        """
        Append data to a Google Sheet
        
        Args:
            spreadsheet_id (str): The ID of the spreadsheet
            range_name (str): The range to append to (e.g., 'Sheet1!A:A')
            values (List[List[Any]]): The data to append
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            body = {
                'values': values
            }
            
            result = self.service.spreadsheets().values().append(
                spreadsheetId=spreadsheet_id,
                range=range_name,
                valueInputOption='RAW',
                insertDataOption='INSERT_ROWS',
                body=body
            ).execute()
            
            print(f'{result.get("updatedCells")} cells appended.')
            return True
            
        except HttpError as error:
            print(f'An error occurred: {error}')
            return False
    
    def create_sheet(self, title: str) -> Optional[str]:
        """
        Create a new Google Sheet
        
        Args:
            title (str): The title of the new spreadsheet
        
        Returns:
            Optional[str]: The ID of the created spreadsheet, or None if failed
        """
        try:
            spreadsheet = {
                'properties': {
                    'title': title
                }
            }
            
            spreadsheet = self.service.spreadsheets().create(
                body=spreadsheet,
                fields='spreadsheetId'
            ).execute()
            
            spreadsheet_id = spreadsheet.get('spreadsheetId')
            print(f'Spreadsheet created with ID: {spreadsheet_id}')
            return spreadsheet_id
            
        except HttpError as error:
            print(f'An error occurred: {error}')
            return None
    
    def get_sheet_info(self, spreadsheet_id: str) -> Dict[str, Any]:
        """
        Get information about a spreadsheet
        
        Args:
            spreadsheet_id (str): The ID of the spreadsheet
        
        Returns:
            Dict[str, Any]: Information about the spreadsheet
        """
        try:
            spreadsheet = self.service.spreadsheets().get(
                spreadsheetId=spreadsheet_id
            ).execute()
            
            return {
                'title': spreadsheet['properties']['title'],
                'sheets': [sheet['properties']['title'] for sheet in spreadsheet['sheets']],
                'spreadsheetId': spreadsheet_id
            }
            
        except HttpError as error:
            print(f'An error occurred: {error}')
            return {}
    
    def clear_sheet(self, spreadsheet_id: str, sheet_name: str) -> bool:
        """
        Clear all data from a specific sheet
        
        Args:
            spreadsheet_id (str): The ID of the spreadsheet
            sheet_name (str): The name of the sheet to clear
        
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            # Clear the entire sheet
            result = self.service.spreadsheets().values().clear(
                spreadsheetId=spreadsheet_id,
                range=f'{sheet_name}!A:ZZ'  # Clear from A to ZZ columns
            ).execute()
            
            print(f'Sheet "{sheet_name}" cleared successfully.')
            return True
            
        except HttpError as error:
            print(f'An error occurred while clearing sheet: {error}')
            return False


def main():
    """Example usage of the GoogleSheetsManager"""
    
    # Initialize the manager
    try:
        sheets_manager = GoogleSheetsManager()
        print("✅ Successfully authenticated with Google Sheets API")
    except FileNotFoundError as e:
        print(f"❌ {e}")
        print("\nTo get started:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create a new project or select an existing one")
        print("3. Enable the Google Sheets API")
        print("4. Create credentials (OAuth 2.0 Client ID)")
        print("5. Download the credentials and save as 'credentials.json' in this directory")
        return
    
    # Example: Create a new spreadsheet
    print("\n📝 Creating a new spreadsheet...")
    spreadsheet_id = sheets_manager.create_sheet("My Test Spreadsheet")
    
    if not spreadsheet_id:
        print("Failed to create spreadsheet")
        return
    
    # Example: Write data to the sheet
    print("\n✍️ Writing data to the sheet...")
    sample_data = [
        ['Name', 'Age', 'City', 'Email'],
        ['John Doe', 30, 'New York', 'john@example.com'],
        ['Jane Smith', 25, 'Los Angeles', 'jane@example.com'],
        ['Bob Johnson', 35, 'Chicago', 'bob@example.com']
    ]
    
    success = sheets_manager.write_sheet(spreadsheet_id, 'Sheet1!A1', sample_data)
    
    if success:
        print("✅ Data written successfully!")
    else:
        print("❌ Failed to write data")
    
    # Example: Read data from the sheet
    print("\n📖 Reading data from the sheet...")
    data = sheets_manager.read_sheet(spreadsheet_id, 'Sheet1!A1:D4')
    
    if data:
        print("📊 Data from the sheet:")
        for row in data:
            print(f"  {row}")
    
    # Example: Append data to the sheet
    print("\n➕ Appending data to the sheet...")
    new_data = [
        ['Alice Brown', 28, 'Miami', 'alice@example.com'],
        ['Charlie Wilson', 42, 'Seattle', 'charlie@example.com']
    ]
    
    success = sheets_manager.append_to_sheet(spreadsheet_id, 'Sheet1!A:A', new_data)
    
    if success:
        print("✅ Data appended successfully!")
    else:
        print("❌ Failed to append data")
    
    # Example: Get sheet information
    print("\nℹ️ Getting sheet information...")
    info = sheets_manager.get_sheet_info(spreadsheet_id)
    
    if info:
        print(f"📋 Sheet Title: {info['title']}")
        print(f"📄 Sheets: {', '.join(info['sheets'])}")
        print(f"🆔 Spreadsheet ID: {info['spreadsheetId']}")
    
    print(f"\n🎉 Done! Your spreadsheet is available at:")
    print(f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}")


if __name__ == '__main__':
    main()
