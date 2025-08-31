 
 
Test script for the AML Detection FastAPI API.
Run this script to test all endpoints after starting the API server.
 

import requests
import json
import time
import sys

 
BASE_URL = "http://localhost:8001"

def test_health_check():
    
    print("Testing health check endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check passed: {data}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to API. Make sure the server is running.")
        return False

def test_model_info():
    
    print("\nTesting model info endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/model/info")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Model info retrieved: {data}")
            return True
        else:
            print(f"❌ Model info failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Model info error: {e}")
        return False

def test_sample_data():
    
    print("\nTesting sample data endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/sample-data")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Sample data retrieved: {data}")
            return True
        else:
            print(f"❌ Sample data failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Sample data error: {e}")
        return False

def test_single_prediction():
    
    print("\nTesting single prediction endpoint...")
    
    
    transaction_data = {
        "From Bank": 1,
        "Account": "ACC001",
        "To Bank": 2,
        "Account.1": "ACC002",
        "Amount Received": 1000.0,
        "Receiving Currency": "USD",
        "Payment Format": "ACH"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/predict/single",
            json=transaction_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Single prediction successful!")
            print(f"   Transaction ID: {data.get('transaction_id')}")
            print(f"   Sender: {data.get('sender')}")
            print(f"   Receiver: {data.get('receiver')}")
            print(f"   Amount: {data.get('amount')}")
            print(f"   Prediction: {data.get('prediction')}")
            print(f"   Anomaly Score: {data.get('anomaly_score')}")
            return True
        else:
            print(f"❌ Single prediction failed: {response.status_code}")
            print(f"Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Single prediction error: {e}")
        return False

def test_batch_prediction():
    
    print("\nTesting batch prediction endpoint...")
    
    
    batch_data = {
        "transactions": [
            {
                "From Bank": 1,
                "Account": "ACC001",
                "To Bank": 2,
                "Account.1": "ACC002",
                "Amount Received": 1000.0,
                "Receiving Currency": "USD",
                "Payment Format": "ACH"
            },
            {
                "From Bank": 3,
                "Account": "ACC003",
                "To Bank": 1,
                "Account.1": "ACC001",
                "Amount Received": 2500.0,
                "Receiving Currency": "EUR",
                "Payment Format": "Wire"
            }
        ]
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/predict/batch",
            json=batch_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Batch prediction successful!")
            print(f"   Total Transactions: {data.get('total_transactions')}")
            print(f"   Suspicious Count: {data.get('suspicious_count')}")
            print(f"   Normal Count: {data.get('normal_count')}")
            
            
            if data.get('transactions'):
                first_tx = data['transactions'][0]
                print(f"   First Transaction:")
                print(f"     ID: {first_tx.get('transaction_id')}")
                print(f"     Prediction: {first_tx.get('prediction')}")
                print(f"     Anomaly Score: {first_tx.get('anomaly_score')}")
            
            return True
        else:
            print(f"❌ Batch prediction failed: {response.status_code}")
            print(f"Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Batch prediction error: {e}")
        return False

def test_detect_endpoint():
    
    print("\nTesting detect endpoint (graph-based response)...")
    
    
    batch_data = {
        "transactions": [
            {
                "From Bank": 1,
                "Account": "ACC001",
                "To Bank": 2,
                "Account.1": "ACC002",
                "Amount Received": 1000.0,
                "Receiving Currency": "USD",
                "Payment Format": "ACH"
            },
            {
                "From Bank": 3,
                "Account": "ACC003",
                "To Bank": 1,
                "Account.1": "ACC001",
                "Amount Received": 2500.0,
                "Receiving Currency": "EUR",
                "Payment Format": "Wire"
            }
        ]
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/detect",
            json=batch_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Detect endpoint successful!")
            print(f"   Nodes (Accounts): {len(data.get('nodes', []))}")
            print(f"   Edges (Transactions): {len(data.get('edges', []))}")
            
            
            if data.get('nodes'):
                print(f"   Account Nodes:")
                for node in data['nodes']:
                    print(f"     {node.get('id')}: Risk Score {node.get('risk_score')}")
            
            # Show edge details
            if data.get('edges'):
                print(f"   Transaction Edges:")
                for edge in data['edges']:
                    print(f"     {edge.get('source')} -> {edge.get('target')}: {edge.get('prediction')} (Score: {edge.get('anomaly_score')})")
                    print(f"       Explanation: {edge.get('explanation')}")
            
            return True
        else:
            print(f"❌ Detect endpoint failed: {response.status_code}")
            print(f"Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Detect endpoint error: {e}")
        return False

def test_csv_upload():
    """Test the CSV upload endpoint with graph-based response."""
    print("\nTesting CSV upload endpoint (graph-based response)...")
    
    # Create sample CSV content
    csv_content = """From Bank,Account,To Bank,Account.1,Amount Received,Receiving Currency,Payment Format
1,ACC001,2,ACC002,1000.0,USD,ACH
3,ACC003,1,ACC001,2500.0,EUR,Wire
5,ACC005,4,ACC004,750.0,GBP,Check"""
    
    try:
        files = {'file': ('test_transactions.csv', csv_content, 'text/csv')}
        response = requests.post(f"{BASE_URL}/predict/csv", files=files)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ CSV upload successful!")
            print(f"   Nodes (Accounts): {len(data.get('nodes', []))}")
            print(f"   Edges (Transactions): {len(data.get('edges', []))}")
            
            # Show node details
            if data.get('nodes'):
                print(f"   Account Nodes:")
                for node in data['nodes']:
                    print(f"     {node.get('id')}: Risk Score {node.get('risk_score')}")
            
            # Show edge details
            if data.get('edges'):
                print(f"   Transaction Edges:")
                for edge in data['edges']:
                    print(f"     {edge.get('source')} -> {edge.get('target')}: {edge.get('prediction')} (Score: {edge.get('anomaly_score')})")
                    print(f"       Explanation: {edge.get('explanation')}")
            
            return True
        else:
            print(f"❌ CSV upload failed: {response.status_code}")
            print(f"Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ CSV upload error: {e}")
        return False

def main():
    """Run all tests."""
    print("🚀 Starting AML Detection API Tests")
    print("=" * 50)
    
    # Check if API is running
    if not test_health_check():
        print("\n❌ API is not running. Please start the server first:")
        print("   python main.py")
        print("   or")
        print("   uvicorn main:app --host 0.0.0.0 --port 8001")
        sys.exit(1)
    
    # Run all tests
    tests = [
        test_model_info,
        test_sample_data,
        test_single_prediction,
        test_batch_prediction,
        test_detect_endpoint,
        test_csv_upload
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
        time.sleep(0.5)  # Small delay between tests
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The API is working correctly.")
        print("\n📋 Response Formats:")
        print("   1. Single/Batch Prediction:")
        print("      - transaction_id, sender, receiver, amount, prediction, anomaly_score")
        print("   2. Graph-based Detection (/detect, /predict/csv):")
        print("      - nodes: accounts with risk scores")
        print("      - edges: transactions with explanations")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
    
    print("\n📖 API Documentation available at:")
    print(f"   {BASE_URL}/docs")
    print(f"   {BASE_URL}/redoc")

if __name__ == "__main__":
    main()
