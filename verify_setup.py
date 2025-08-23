#!/usr/bin/env python3
"""
Verification script to check if Google Sheets API setup is correct
"""

import os
import json
from pathlib import Path


def check_credentials_file():
    """Check if credentials.json exists and has correct format"""
    print("🔍 Checking credentials.json file...")
    
    # Check if file exists
    if not os.path.exists('credentials.json'):
        print("❌ credentials.json file not found!")
        print("   Please download it from Google Cloud Console and place it in this directory.")
        return False
    
    # Check if file is readable
    try:
        with open('credentials.json', 'r') as f:
            credentials = json.load(f)
    except json.JSONDecodeError:
        print("❌ credentials.json is not valid JSON!")
        print("   Please make sure you downloaded the correct file from Google Cloud Console.")
        return False
    except Exception as e:
        print(f"❌ Error reading credentials.json: {e}")
        return False
    
    # Check required fields
    required_fields = ['client_id', 'client_secret', 'project_id']
    missing_fields = []
    
    for field in required_fields:
        if field not in credentials:
            missing_fields.append(field)
    
    if missing_fields:
        print(f"❌ credentials.json is missing required fields: {', '.join(missing_fields)}")
        print("   Please download a fresh copy from Google Cloud Console.")
        return False
    
    print("✅ credentials.json file is valid!")
    print(f"   Project ID: {credentials.get('project_id', 'N/A')}")
    print(f"   Client ID: {credentials.get('client_id', 'N/A')[:20]}...")
    return True


def check_virtual_environment():
    """Check if virtual environment is activated"""
    print("\n🔍 Checking virtual environment...")
    
    if 'VIRTUAL_ENV' in os.environ:
        print("✅ Virtual environment is activated!")
        print(f"   Environment: {os.environ['VIRTUAL_ENV']}")
        return True
    else:
        print("⚠️  Virtual environment not detected.")
        print("   Run: source venv/bin/activate")
        return False


def check_dependencies():
    """Check if required packages are installed"""
    print("\n🔍 Checking required packages...")
    
    required_packages = [
        ('google.auth', 'google-auth'),
        ('google_auth_oauthlib', 'google-auth-oauthlib'),
        ('google_auth_httplib2', 'google-auth-httplib2'),
        ('googleapiclient', 'google-api-python-client')
    ]
    
    missing_packages = []
    
    for import_name, package_name in required_packages:
        try:
            __import__(import_name)
            print(f"✅ {package_name} is installed")
        except ImportError:
            print(f"❌ {package_name} is missing")
            missing_packages.append(package_name)
    
    if missing_packages:
        print(f"\n❌ Missing packages: {', '.join(missing_packages)}")
        print("   Run: pip install -r requirements.txt")
        return False
    
    print("✅ All required packages are installed!")
    return True


def check_file_structure():
    """Check if all required files are present"""
    print("\n🔍 Checking project structure...")
    
    required_files = [
        'google_sheets_manager.py',
        'requirements.txt',
        'README.md'
    ]
    
    missing_files = []
    
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file} exists")
        else:
            print(f"❌ {file} is missing")
            missing_files.append(file)
    
    if missing_files:
        print(f"\n❌ Missing files: {', '.join(missing_files)}")
        return False
    
    print("✅ All required files are present!")
    return True


def main():
    """Run all verification checks"""
    print("🚀 Google Sheets Manager - Setup Verification")
    print("=" * 50)
    
    checks_passed = 0
    total_checks = 4
    
    # Run all checks
    if check_file_structure():
        checks_passed += 1
    
    if check_virtual_environment():
        checks_passed += 1
    
    if check_dependencies():
        checks_passed += 1
    
    if check_credentials_file():
        checks_passed += 1
    
    # Summary
    print("\n" + "=" * 50)
    print(f"📊 Verification Results: {checks_passed}/{total_checks} checks passed")
    
    if checks_passed == total_checks:
        print("🎉 All checks passed! Your setup is ready.")
        print("\nNext steps:")
        print("1. Run: python google_sheets_manager.py")
        print("2. Follow the authentication flow in your browser")
        print("3. Grant permissions when prompted")
    else:
        print("❌ Some checks failed. Please fix the issues above before proceeding.")
        print("\nFor detailed setup instructions, see README.md")


if __name__ == '__main__':
    main()
