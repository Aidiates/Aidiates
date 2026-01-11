#!/usr/bin/env python3
"""
Comprehensive Backend API Tests for Confessly
Tests all endpoints: confession creation, fetching, reactions, and reporting
"""

import requests
import json
import time
from datetime import datetime
import random

# Backend URL from frontend .env
BASE_URL = "https://confess-freely.preview.emergentagent.com/api"

class ConfesslyAPITester:
    def __init__(self):
        self.base_url = BASE_URL
        self.device_id = "test_device_123"
        self.confession_ids = []
        self.test_results = {
            "create_confession": {"passed": 0, "failed": 0, "details": []},
            "get_confessions": {"passed": 0, "failed": 0, "details": []},
            "add_reaction": {"passed": 0, "failed": 0, "details": []},
            "report_confession": {"passed": 0, "failed": 0, "details": []}
        }
    
    def log_result(self, test_name, success, message):
        """Log test result"""
        if success:
            self.test_results[test_name]["passed"] += 1
            print(f"✅ {test_name}: {message}")
        else:
            self.test_results[test_name]["failed"] += 1
            print(f"❌ {test_name}: {message}")
        
        self.test_results[test_name]["details"].append({
            "success": success,
            "message": message,
            "timestamp": datetime.now().isoformat()
        })
    
    def test_create_confession(self):
        """Test POST /api/confession endpoint"""
        print("\n🧪 Testing POST /api/confession...")
        
        # Test 1: Valid confession creation
        try:
            confession_data = {
                "text": "This is my first anonymous confession for testing. I hope this works! 🤞",
                "device_id": self.device_id
            }
            
            response = requests.post(f"{self.base_url}/confession", json=confession_data, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                # Check required fields
                required_fields = ["id", "text", "region", "votes", "device_id", "rate_limit"]
                missing_fields = [field for field in required_fields if field not in data]
                
                if missing_fields:
                    self.log_result("create_confession", False, f"Missing fields: {missing_fields}")
                else:
                    self.confession_ids.append(data["id"])
                    region = data.get("region", "Unknown")
                    rate_limit_info = data.get("rate_limit", {})
                    
                    self.log_result("create_confession", True, 
                                  f"Confession created successfully. ID: {data['id'][:8]}..., Region: {region}, Rate limit count: {rate_limit_info.get('count', 'N/A')}")
            else:
                self.log_result("create_confession", False, f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_result("create_confession", False, f"Exception: {str(e)}")
        
        # Test 2: Create multiple confessions to test rate limiting
        print("\n🧪 Testing rate limiting with multiple confessions...")
        
        test_confessions = [
            "Second confession to test rate limiting functionality.",
            "Third confession - checking if warnings appear properly.",
            "Fourth confession - rate limit should be getting triggered soon.",
            "Fifth confession - this should definitely show a warning message! ⚠️",
            "Sixth confession - testing the stronger warning message now."
        ]
        
        for i, text in enumerate(test_confessions, 2):
            try:
                confession_data = {
                    "text": text,
                    "device_id": self.device_id
                }
                
                response = requests.post(f"{self.base_url}/confession", json=confession_data, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    self.confession_ids.append(data["id"])
                    
                    rate_limit = data.get("rate_limit", {})
                    warning = rate_limit.get("warning")
                    count = rate_limit.get("count", 0)
                    
                    if count >= 3 and warning:
                        self.log_result("create_confession", True, 
                                      f"Rate limit warning triggered at count {count}: {warning}")
                    elif count >= 3 and not warning:
                        self.log_result("create_confession", False, 
                                      f"Rate limit should show warning at count {count} but none found")
                    else:
                        self.log_result("create_confession", True, 
                                      f"Confession {i} created, count: {count}")
                else:
                    self.log_result("create_confession", False, f"HTTP {response.status_code}: {response.text}")
                    
                # Small delay between requests
                time.sleep(0.5)
                
            except Exception as e:
                self.log_result("create_confession", False, f"Exception on confession {i}: {str(e)}")
        
        # Test 3: Create confessions with different device IDs for variety
        print("\n🧪 Creating additional confessions for testing mixed ordering...")
        
        additional_confessions = [
            {"text": "Anonymous confession from device 2 - testing mixed ordering algorithm.", "device_id": "test_device_456"},
            {"text": "Device 3 confession - checking if trending scores work correctly! 📈", "device_id": "test_device_789"},
            {"text": "Another confession to populate the feed with diverse content.", "device_id": "test_device_101"},
            {"text": "Testing the confession system with emoji support! 😊🎉✨", "device_id": "test_device_202"}
        ]
        
        for confession in additional_confessions:
            try:
                response = requests.post(f"{self.base_url}/confession", json=confession, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    self.confession_ids.append(data["id"])
                    self.log_result("create_confession", True, f"Additional confession created: {data['id'][:8]}...")
                else:
                    self.log_result("create_confession", False, f"Failed to create additional confession: {response.status_code}")
            except Exception as e:
                self.log_result("create_confession", False, f"Exception creating additional confession: {str(e)}")
    
    def test_get_confessions(self):
        """Test GET /api/confessions endpoint"""
        print("\n🧪 Testing GET /api/confessions...")
        
        # Test 1: Default pagination
        try:
            response = requests.get(f"{self.base_url}/confessions", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if isinstance(data, list):
                    self.log_result("get_confessions", True, 
                                  f"Default pagination successful. Retrieved {len(data)} confessions")
                    
                    # Check confession structure
                    if data:
                        confession = data[0]
                        required_fields = ["id", "text", "created_at", "region", "votes"]
                        missing_fields = [field for field in required_fields if field not in confession]
                        
                        if missing_fields:
                            self.log_result("get_confessions", False, f"Confession missing fields: {missing_fields}")
                        else:
                            # Check if trending scores are being calculated (mixed ordering working)
                            self.log_result("get_confessions", True, 
                                          f"Confession structure valid. Sample: ID={confession['id'][:8]}..., Region={confession['region']}")
                else:
                    self.log_result("get_confessions", False, f"Expected list, got: {type(data)}")
            else:
                self.log_result("get_confessions", False, f"HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_result("get_confessions", False, f"Exception: {str(e)}")
        
        # Test 2: Custom pagination
        try:
            response = requests.get(f"{self.base_url}/confessions?skip=2&limit=5", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if isinstance(data, list) and len(data) <= 5:
                    self.log_result("get_confessions", True, 
                                  f"Custom pagination (skip=2, limit=5) successful. Retrieved {len(data)} confessions")
                else:
                    self.log_result("get_confessions", False, 
                                  f"Custom pagination failed. Expected ≤5 items, got {len(data) if isinstance(data, list) else 'non-list'}")
            else:
                self.log_result("get_confessions", False, f"Custom pagination HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_result("get_confessions", False, f"Custom pagination exception: {str(e)}")
        
        # Test 3: Large skip value
        try:
            response = requests.get(f"{self.base_url}/confessions?skip=100&limit=10", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                self.log_result("get_confessions", True, 
                              f"Large skip value handled correctly. Retrieved {len(data)} confessions")
            else:
                self.log_result("get_confessions", False, f"Large skip HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_result("get_confessions", False, f"Large skip exception: {str(e)}")
    
    def test_add_reaction(self):
        """Test POST /api/reaction endpoint"""
        print("\n🧪 Testing POST /api/reaction...")
        
        if not self.confession_ids:
            self.log_result("add_reaction", False, "No confession IDs available for testing reactions")
            return
        
        # Test each emoji type
        emoji_types = ["shocked", "laugh", "heart", "shush", "sad"]
        test_confession_id = self.confession_ids[0]
        
        for emoji in emoji_types:
            try:
                reaction_data = {
                    "confession_id": test_confession_id,
                    "emoji": emoji,
                    "device_id": f"reaction_device_{emoji}"
                }
                
                response = requests.post(f"{self.base_url}/reaction", json=reaction_data, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # Check if votes were updated
                    votes = data.get("votes", {})
                    if emoji in votes and votes[emoji] > 0:
                        self.log_result("add_reaction", True, 
                                      f"Reaction '{emoji}' added successfully. Count: {votes[emoji]}")
                    else:
                        self.log_result("add_reaction", False, 
                                      f"Reaction '{emoji}' not properly recorded in votes")
                else:
                    self.log_result("add_reaction", False, 
                                  f"Reaction '{emoji}' failed: HTTP {response.status_code}")
                    
            except Exception as e:
                self.log_result("add_reaction", False, f"Exception adding '{emoji}' reaction: {str(e)}")
        
        # Test invalid emoji
        try:
            invalid_reaction = {
                "confession_id": test_confession_id,
                "emoji": "invalid_emoji",
                "device_id": "test_device_invalid"
            }
            
            response = requests.post(f"{self.base_url}/reaction", json=invalid_reaction, timeout=10)
            
            if response.status_code == 400:
                self.log_result("add_reaction", True, "Invalid emoji properly rejected with 400 status")
            else:
                self.log_result("add_reaction", False, 
                              f"Invalid emoji should return 400, got {response.status_code}")
                
        except Exception as e:
            self.log_result("add_reaction", False, f"Exception testing invalid emoji: {str(e)}")
        
        # Test invalid confession ID
        try:
            invalid_id_reaction = {
                "confession_id": "507f1f77bcf86cd799439011",  # Valid ObjectId format but non-existent
                "emoji": "heart",
                "device_id": "test_device_invalid_id"
            }
            
            response = requests.post(f"{self.base_url}/reaction", json=invalid_id_reaction, timeout=10)
            
            if response.status_code == 404:
                self.log_result("add_reaction", True, "Invalid confession ID properly rejected with 404 status")
            else:
                self.log_result("add_reaction", False, 
                              f"Invalid confession ID should return 404, got {response.status_code}")
                
        except Exception as e:
            self.log_result("add_reaction", False, f"Exception testing invalid confession ID: {str(e)}")
    
    def test_report_confession(self):
        """Test POST /api/report endpoint"""
        print("\n🧪 Testing POST /api/report...")
        
        if not self.confession_ids:
            self.log_result("report_confession", False, "No confession IDs available for testing reports")
            return
        
        # Test valid report
        try:
            test_confession_id = self.confession_ids[-1]  # Use last confession
            report_data = {
                "confession_id": test_confession_id,
                "reason": "Testing report functionality - inappropriate content",
                "device_id": "report_test_device"
            }
            
            response = requests.post(f"{self.base_url}/report", json=report_data, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get("success") and "message" in data:
                    self.log_result("report_confession", True, 
                                  f"Report submitted successfully: {data['message']}")
                else:
                    self.log_result("report_confession", False, 
                                  f"Report response missing success/message fields: {data}")
            else:
                self.log_result("report_confession", False, 
                              f"Report failed: HTTP {response.status_code}: {response.text}")
                
        except Exception as e:
            self.log_result("report_confession", False, f"Exception reporting confession: {str(e)}")
        
        # Test invalid confession ID
        try:
            invalid_report = {
                "confession_id": "507f1f77bcf86cd799439011",  # Valid ObjectId format but non-existent
                "reason": "Testing invalid ID handling",
                "device_id": "report_test_device_invalid"
            }
            
            response = requests.post(f"{self.base_url}/report", json=invalid_report, timeout=10)
            
            if response.status_code == 404:
                self.log_result("report_confession", True, "Invalid confession ID properly rejected with 404 status")
            else:
                self.log_result("report_confession", False, 
                              f"Invalid confession ID should return 404, got {response.status_code}")
                
        except Exception as e:
            self.log_result("report_confession", False, f"Exception testing invalid report ID: {str(e)}")
    
    def run_all_tests(self):
        """Run all API tests"""
        print("🚀 Starting Confessly Backend API Tests")
        print(f"📡 Testing against: {self.base_url}")
        print("=" * 60)
        
        # Run tests in order
        self.test_create_confession()
        self.test_get_confessions()
        self.test_add_reaction()
        self.test_report_confession()
        
        # Print summary
        print("\n" + "=" * 60)
        print("📊 TEST SUMMARY")
        print("=" * 60)
        
        total_passed = 0
        total_failed = 0
        
        for test_name, results in self.test_results.items():
            passed = results["passed"]
            failed = results["failed"]
            total_passed += passed
            total_failed += failed
            
            status = "✅ PASS" if failed == 0 else "❌ FAIL" if passed == 0 else "⚠️ PARTIAL"
            print(f"{test_name:20} | {status:10} | Passed: {passed:2} | Failed: {failed:2}")
        
        print("-" * 60)
        print(f"{'TOTAL':20} | {'':10} | Passed: {total_passed:2} | Failed: {total_failed:2}")
        
        if total_failed == 0:
            print("\n🎉 All tests passed! Backend API is working correctly.")
        else:
            print(f"\n⚠️ {total_failed} test(s) failed. Check details above.")
        
        return total_failed == 0

if __name__ == "__main__":
    tester = ConfesslyAPITester()
    success = tester.run_all_tests()
    exit(0 if success else 1)