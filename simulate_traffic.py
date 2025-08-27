#!/usr/bin/env python3
"""
Traffic simulation script to generate load for the FastAPI service.
This script will make requests to various endpoints to generate metrics, logs, and traces.
"""

import requests
import time
import random
import threading
from concurrent.futures import ThreadPoolExecutor
import argparse

# Service configuration
BASE_URL = "http://localhost:8000"

# Endpoints to test
ENDPOINTS = [
    "/",
    "/health", 
    "/slow",
    "/error",
    "/users/1",
    "/users/42",
    "/users/100",
    "/users/-1",  # This will cause errors
]

def make_request(endpoint):
    """Make a single request to the specified endpoint."""
    try:
        url = f"{BASE_URL}{endpoint}"
        response = requests.get(url, timeout=5)
        print(f"✓ {endpoint} -> {response.status_code} ({response.elapsed.total_seconds():.3f}s)")
        return response.status_code
    except requests.RequestException as e:
        print(f"✗ {endpoint} -> Error: {e}")
        return None

def generate_traffic(duration_minutes=10, requests_per_minute=60):
    """Generate continuous traffic for the specified duration."""
    print(f"🚀 Starting traffic generation for {duration_minutes} minutes")
    print(f"📊 Target: {requests_per_minute} requests per minute")
    
    end_time = time.time() + (duration_minutes * 60)
    request_interval = 60.0 / requests_per_minute
    
    request_count = 0
    
    with ThreadPoolExecutor(max_workers=10) as executor:
        while time.time() < end_time:
            # Select random endpoint with weights
            weights = [0.4, 0.2, 0.1, 0.1, 0.05, 0.05, 0.05, 0.05]  # Higher weight for common endpoints
            endpoint = random.choices(ENDPOINTS, weights=weights)[0]
            
            # Submit request asynchronously
            executor.submit(make_request, endpoint)
            request_count += 1
            
            # Wait before next request
            time.sleep(request_interval + random.uniform(-0.1, 0.1))  # Add some jitter
    
    print(f"🎯 Traffic generation completed. Total requests: {request_count}")

def burst_traffic(burst_count=50, burst_interval=0.1):
    """Generate a burst of traffic to test high load scenarios."""
    print(f"💥 Generating burst traffic: {burst_count} requests")
    
    with ThreadPoolExecutor(max_workers=20) as executor:
        futures = []
        for i in range(burst_count):
            endpoint = random.choice(ENDPOINTS)
            future = executor.submit(make_request, endpoint)
            futures.append(future)
            time.sleep(burst_interval)
        
        # Wait for all requests to complete
        for future in futures:
            future.result()
    
    print("💥 Burst traffic completed")

def health_check():
    """Check if the service is running."""
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Service is healthy and ready")
            return True
        else:
            print(f"⚠️ Service returned status {response.status_code}")
            return False
    except requests.RequestException as e:
        print(f"❌ Service is not accessible: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Generate traffic for FastAPI monitoring demo")
    parser.add_argument("--duration", type=int, default=10, help="Duration in minutes (default: 10)")
    parser.add_argument("--rate", type=int, default=60, help="Requests per minute (default: 60)")
    parser.add_argument("--burst", action="store_true", help="Generate burst traffic instead")
    parser.add_argument("--check", action="store_true", help="Only check service health")
    
    args = parser.parse_args()
    
    if args.check:
        health_check()
        return
    
    # Check service health first
    if not health_check():
        print("🛑 Service is not available. Please start the service first.")
        print("💡 Run: docker-compose up -d")
        return
    
    try:
        if args.burst:
            burst_traffic()
        else:
            generate_traffic(args.duration, args.rate)
    except KeyboardInterrupt:
        print("\n🛑 Traffic generation stopped by user")

if __name__ == "__main__":
    main()
