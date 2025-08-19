"""
Test script to verify the error handling improvements in CompetitorFundInvestors.py
"""
import os
import sys
import json
import pandas as pd
from datetime import datetime

# Import functions from CompetitorFundInvestors
from CompetitorFundInvestors import (
    login, 
    get_headers,
    check_for_new_articles,
    get_fund_info,
    get_investor_aum,
    get_fund_investor_relationships,
    export_fund_data,
    export_investors_when_available,
    save_article_counts,
    load_article_counts
)

def test_login_error_handling():
    """Test login error handling with invalid credentials"""
    print("\n===== Testing Login Error Handling =====")
    
    # Save original environment variables
    original_email = os.environ.get('API_EMAIL', '')
    original_password = os.environ.get('API_PASSWORD', '')
    
    # Set correct credentials first to ensure they work
    os.environ['API_EMAIL'] = "jdarr@cannaellc.com"
    os.environ['API_PASSWORD'] = "QuantCredit25!@#"
    
    # Test with correct credentials first
    print("Testing with correct credentials first...")
    try:
        auth_token = login()
        print(f"✅ Correct credentials work: Got token {auth_token[:10]}...")
    except Exception as e:
        print(f"❌ Error with correct credentials: {str(e)}")
        print("Cannot proceed with further tests if correct credentials don't work")
        return
    
    try:
        # Set invalid credentials
        os.environ['API_EMAIL'] = 'invalid@example.com'
        os.environ['API_PASSWORD'] = 'wrongpassword'
        
        # Attempt login with invalid credentials
        print("\nAttempting login with invalid credentials...")
        try:
            auth_token = login()
            print("❌ Test failed: Login should have failed with invalid credentials")
        except Exception as e:
            print(f"✅ Test passed: Login correctly failed with error: {str(e)}")
    
    finally:
        # Restore original environment variables or set to known good values
        if original_email:
            os.environ['API_EMAIL'] = original_email
        else:
            os.environ['API_EMAIL'] = "jdarr@cannaellc.com"
            
        if original_password:
            os.environ['API_PASSWORD'] = original_password
        else:
            os.environ['API_PASSWORD'] = "QuantCredit25!@#"

def test_article_check_error_handling():
    """Test error handling in check_for_new_articles function"""
    print("\n===== Testing Article Check Error Handling =====")
    
    # Test with invalid headers
    print("Testing with invalid headers...")
    try:
        invalid_headers = {"Authorization": "Bearer invalid_token"}
        check_for_new_articles(invalid_headers)
        print("❌ Test failed: Should have raised an exception with invalid token")
    except Exception as e:
        print(f"✅ Test passed: Correctly handled invalid headers with error: {str(e)}")
    
    # Test with valid headers but non-existent fund ID
    print("\nTesting with non-existent fund ID...")
    try:
        # Get valid headers
        auth_token = login()
        headers = get_headers(auth_token)
        
        # Save original FUND_IDS
        import CompetitorFundInvestors
        original_fund_ids = CompetitorFundInvestors.FUND_IDS.copy()
        
        # Temporarily add an invalid fund ID
        CompetitorFundInvestors.FUND_IDS.append(999999)
        
        # This should handle the error for the invalid fund ID but continue with valid ones
        result = check_for_new_articles(headers)
        print(f"✅ Test passed: Successfully handled non-existent fund ID and returned {len(result)} results")
        
        # Restore original FUND_IDS
        CompetitorFundInvestors.FUND_IDS = original_fund_ids
        
    except Exception as e:
        print(f"❌ Test failed: Should have handled non-existent fund ID gracefully: {str(e)}")

def test_fund_info_error_handling():
    """Test error handling in get_fund_info function"""
    print("\n===== Testing Fund Info Error Handling =====")
    
    # Test with invalid fund ID
    print("Testing with invalid fund ID...")
    try:
        # Get valid headers
        auth_token = login()
        headers = get_headers(auth_token)
        
        # Try to get info for non-existent fund
        fund_info = get_fund_info(headers, 999999)
        print("❌ Test failed: Should have raised an exception with invalid fund ID")
    except Exception as e:
        print(f"✅ Test passed: Correctly handled invalid fund ID with error: {str(e)}")

def test_investor_aum_error_handling():
    """Test error handling in get_investor_aum function"""
    print("\n===== Testing Investor AUM Error Handling =====")
    
    # Test with invalid investor ID
    print("Testing with invalid investor ID...")
    try:
        # Get valid headers
        auth_token = login()
        headers = get_headers(auth_token)
        
        # Try to get AUM for non-existent investor
        aum = get_investor_aum(headers, 999999)
        print(f"✅ Test passed: Handled invalid investor ID gracefully and returned: {aum}")
    except Exception as e:
        print(f"❌ Test failed: Should have handled invalid investor ID gracefully: {str(e)}")

def test_fund_investor_relationships_error_handling():
    """Test error handling in get_fund_investor_relationships function"""
    print("\n===== Testing Fund-Investor Relationships Error Handling =====")
    
    try:
        # Get valid headers
        auth_token = login()
        headers = get_headers(auth_token)
        
        # Save original FUND_IDS
        import CompetitorFundInvestors
        original_fund_ids = CompetitorFundInvestors.FUND_IDS.copy()
        
        # Add an invalid fund ID to test error handling
        CompetitorFundInvestors.FUND_IDS.append(999999)
        
        # This should handle the error for the invalid fund ID but continue with valid ones
        result = get_fund_investor_relationships(headers)
        print(f"✅ Test passed: Successfully handled mixed valid/invalid fund IDs and returned {len(result)} relationships")
        
        # Restore original FUND_IDS
        CompetitorFundInvestors.FUND_IDS = original_fund_ids
        
    except Exception as e:
        print(f"❌ Test failed: Should have handled mixed valid/invalid fund IDs gracefully: {str(e)}")

def test_export_functions_error_handling():
    """Test error handling in export functions"""
    print("\n===== Testing Export Functions Error Handling =====")
    
    # Test export_fund_data with invalid preferences
    print("Testing export_fund_data with invalid preferences...")
    try:
        result = export_fund_data(preferences={"invalid": "preference"})
        print(f"✅ Test passed: Successfully handled invalid preferences and returned: {result}")
    except Exception as e:
        print(f"❌ Test failed: Should have handled invalid preferences gracefully: {str(e)}")
    
    # Test export_investors_when_available with invalid filename path
    print("\nTesting export_investors_when_available with invalid filename path...")
    try:
        result = export_investors_when_available(filename="/invalid/path/that/does/not/exist/file.csv")
        print(f"✅ Test passed: Successfully handled invalid path and returned: {result}")
    except Exception as e:
        print(f"❌ Test failed: Should have handled invalid path gracefully: {str(e)}")

def test_article_counts_error_handling():
    """Test error handling in article counts functions"""
    print("\n===== Testing Article Counts Error Handling =====")
    
    # Test save_article_counts with invalid path
    print("Testing save_article_counts with invalid path...")
    try:
        result = save_article_counts({"fund1": 5, "fund2": 10}, filename="/invalid/path/that/does/not/exist/counts.json")
        print(f"✅ Test passed: Successfully handled invalid path and returned: {result}")
    except Exception as e:
        print(f"❌ Test failed: Should have handled invalid path gracefully: {str(e)}")
    
    # Test load_article_counts with non-existent file
    print("\nTesting load_article_counts with non-existent file...")
    try:
        result = load_article_counts(filename="non_existent_file_12345.json")
        print(f"✅ Test passed: Successfully handled non-existent file and returned: {result}")
    except Exception as e:
        print(f"❌ Test failed: Should have handled non-existent file gracefully: {str(e)}")
    
    # Test load_article_counts with invalid JSON
    print("\nTesting load_article_counts with invalid JSON...")
    try:
        # Create a file with invalid JSON
        with open("invalid_json_test.json", "w") as f:
            f.write("{invalid json content")
        
        result = load_article_counts(filename="invalid_json_test.json")
        print(f"✅ Test passed: Successfully handled invalid JSON and returned: {result}")
        
        # Clean up test file
        os.remove("invalid_json_test.json")
    except Exception as e:
        print(f"❌ Test failed: Should have handled invalid JSON gracefully: {str(e)}")
        # Clean up test file if it exists
        if os.path.exists("invalid_json_test.json"):
            os.remove("invalid_json_test.json")

def run_all_tests():
    """Run all error handling tests"""
    print("\n========== RUNNING ERROR HANDLING TESTS ==========")
    print(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    try:
        test_login_error_handling()
        test_article_check_error_handling()
        test_fund_info_error_handling()
        test_investor_aum_error_handling()
        test_fund_investor_relationships_error_handling()
        test_export_functions_error_handling()
        test_article_counts_error_handling()
        
        print("\n========== ALL TESTS COMPLETED ==========")
        print(f"Test finished at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    except Exception as e:
        print(f"\n❌ ERROR IN TEST RUNNER: {str(e)}")
        print(f"Test aborted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == "__main__":
    run_all_tests()
