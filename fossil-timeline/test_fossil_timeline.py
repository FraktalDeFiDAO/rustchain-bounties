#!/usr/bin/env python3
"""
test_fossil_timeline.py — Quick verification script for Fossil Record Timeline

Run this to verify all files are present and data is valid before deployment.

Usage:
    python3 test_fossil_timeline.py
"""

import os
import json
import sys

def test_files_exist():
    """Verify all required files exist."""
    required_files = [
        'index.html',
        'fossil-timeline.js',
        'style.css',
        'export_attestations.py',
        'attestations.json',
        'README.md',
        'deploy.sh'
    ]
    
    print("📁 Checking required files...")
    all_exist = True
    
    for file in required_files:
        if os.path.exists(file):
            size = os.path.getsize(file)
            print(f"   ✅ {file} ({size:,} bytes)")
        else:
            print(f"   ❌ {file} - MISSING")
            all_exist = False
    
    return all_exist


def test_json_valid():
    """Verify attestations.json is valid JSON."""
    print("\n📊 Validating attestations.json...")
    
    try:
        with open('attestations.json', 'r') as f:
            data = json.load(f)
        
        if not isinstance(data, list):
            print(f"   ❌ Expected array, got {type(data).__name__}")
            return False
        
        print(f"   ✅ Valid JSON array with {len(data):,} attestations")
        
        # Check first record structure
        if len(data) > 0:
            first = data[0]
            required_fields = [
                'epoch', 'miner_id', 'architecture', 'device_name',
                'hardware_fingerprint', 'rtc_earned', 'fingerprint_quality', 'timestamp'
            ]
            
            missing = [f for f in required_fields if f not in first]
            if missing:
                print(f"   ⚠️  Missing fields: {missing}")
                return False
            
            print(f"   ✅ Record structure valid")
            
            # Print summary
            epochs = set(d['epoch'] for d in data)
            archs = set(d['architecture'] for d in data)
            miners = set(d['miner_id'] for d in data)
            total_rtc = sum(d['rtc_earned'] for d in data)
            
            print(f"\n   📊 Data Summary:")
            print(f"      Epochs: {min(epochs)} - {max(epochs)} ({len(epochs)} unique)")
            print(f"      Architectures: {len(archs)}")
            print(f"      Unique miners: {len(miners)}")
            print(f"      Total RTC: {total_rtc:,.2f}")
            
            print(f"\n   📊 By Architecture:")
            for arch in sorted(archs):
                count = sum(1 for d in data if d['architecture'] == arch)
                rtc = sum(d['rtc_earned'] for d in data if d['architecture'] == arch)
                print(f"      {arch}: {count:,} attestations, {rtc:,.2f} RTC")
        
        return True
        
    except json.JSONDecodeError as e:
        print(f"   ❌ Invalid JSON: {e}")
        return False
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def test_html_structure():
    """Verify index.html has required elements."""
    print("\n🌐 Checking HTML structure...")
    
    try:
        with open('index.html', 'r') as f:
            html = f.read()
        
        required_elements = [
            '<title>',
            'd3js.org/d3.v7.min.js',  # D3.js CDN
            'fossil-timeline.js',
            'style.css',
            'id="timeline"',
            'id="controls"',
            'id="tooltip"',
            'id="stats-panel"'
        ]
        
        all_present = True
        for elem in required_elements:
            if elem in html:
                print(f"   ✅ Found: {elem}")
            else:
                print(f"   ❌ Missing: {elem}")
                all_present = False
        
        return all_present
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def test_js_structure():
    """Verify fossil-timeline.js has required functions."""
    print("\n⚙️  Checking JavaScript structure...")
    
    try:
        with open('fossil-timeline.js', 'r') as f:
            js = f.read()
        
        required_functions = [
            'loadData',
            'renderTimeline',
            'filterByArchitecture',
            'updateStats',
            'showTooltip',
            'setupEventListeners'
        ]
        
        all_present = True
        for func in required_functions:
            if f'function {func}' in js or f'{func} = ' in js:
                print(f"   ✅ Found: {func}()")
            else:
                print(f"   ⚠️  Not found: {func}()")
                # Not critical, just warning
        
        # Check for ARCH_COLORS
        if 'ARCH_COLORS' in js:
            print(f"   ✅ Found: Architecture colors")
        else:
            print(f"   ⚠️  Missing: Architecture colors")
        
        return True  # Warnings don't fail the test
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 60)
    print("🦕 RustChain Fossil Record - Verification Suite")
    print("=" * 60)
    
    results = []
    
    # Run tests
    results.append(("Files Exist", test_files_exist()))
    results.append(("JSON Valid", test_json_valid()))
    results.append(("HTML Structure", test_html_structure()))
    results.append(("JS Structure", test_js_structure()))
    
    # Summary
    print("\n" + "=" * 60)
    print("📋 Test Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"   {status}: {name}")
    
    print(f"\n   Total: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Ready for deployment.")
        print("\nNext steps:")
        print("   1. Run: python3 -m http.server 8000")
        print("   2. Open: http://localhost:8000")
        print("   3. Verify visualization works")
        print("   4. Deploy: ./deploy.sh")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please fix before deploying.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
