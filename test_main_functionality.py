import os
import sys
from CompetitorFundInvestors import (
    login, 
    get_headers, 
    get_fund_info, 
    get_fund_investors,
    export_investors_when_available
)

def test_main_functionality():
    """Test the main functionality of CompetitorFundInvestors.py"""
    print("Starting test of main functionality...")
    sys.stdout.flush()
    
    try:
        # Get authentication token
        auth_token = login()
        print("✅ Got authentication token")
        sys.stdout.flush()
        
        # Get headers for API requests
        headers = get_headers(auth_token)
        print("✅ Created request headers")
        sys.stdout.flush()
        
        # Test getting fund info
        fund_id = 18240  # 400 Capital
        print(f"Testing get_fund_info for fund {fund_id}...")
        sys.stdout.flush()
        
        fund_info = get_fund_info(fund_id, headers)
        if fund_info:
            print(f"✅ Successfully retrieved fund info for {fund_info.get('name', 'Unknown Fund')}")
            print(f"   Fund keys: {list(fund_info.keys())}")
        else:
            print("❌ Failed to retrieve fund info")
        sys.stdout.flush()
        
        # Test getting fund investors
        print(f"Testing get_fund_investors for fund {fund_id}...")
        sys.stdout.flush()
        
        investors = get_fund_investors(fund_id, headers)
        if investors:
            print(f"✅ Successfully retrieved {len(investors)} investors for fund {fund_id}")
            if investors:
                sample = investors[0]
                print(f"   Sample investor keys: {list(sample.keys())}")
        else:
            print("❌ Failed to retrieve fund investors")
        sys.stdout.flush()
        
        # Test exporting investors
        print("Testing export_investors_when_available...")
        sys.stdout.flush()
        
        export_result = export_investors_when_available(headers)
        print(f"✅ Export completed: {export_result}")
        sys.stdout.flush()
        
        print("All tests completed successfully!")
        
    except Exception as e:
        print(f"❌ Error during testing: {str(e)}")
        import traceback
        traceback.print_exc()
    
    sys.stdout.flush()

if __name__ == "__main__":
    test_main_functionality()
