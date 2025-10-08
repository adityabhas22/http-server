import requests
import json
import os

BASE_URL = "http://localhost:8080"

def test_get_root():
    print("\n[TEST] GET / (root)")
    response = requests.get(f"{BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(f"Content-Type: {response.headers.get('Content-Type')}")
    print(f"Content-Length: {response.headers.get('Content-Length')}")
    assert response.status_code == 200
    assert "text/html" in response.headers.get('Content-Type')
    print("✓ PASSED")

def test_get_html():
    print("\n[TEST] GET /about.html")
    response = requests.get(f"{BASE_URL}/about.html")
    print(f"Status: {response.status_code}")
    assert response.status_code == 200
    print("✓ PASSED")

def test_get_binary_txt():
    print("\n[TEST] GET /sample.txt (binary download)")
    response = requests.get(f"{BASE_URL}/sample.txt")
    print(f"Status: {response.status_code}")
    print(f"Content-Type: {response.headers.get('Content-Type')}")
    print(f"Content-Disposition: {response.headers.get('Content-Disposition')}")
    assert response.status_code == 200
    assert response.headers.get('Content-Type') == 'application/octet-stream'
    assert 'attachment' in response.headers.get('Content-Disposition', '')
    print("✓ PASSED")

def test_get_png_image():
    print("\n[TEST] GET /laptop_2mb.png (PNG download)")
    response = requests.get(f"{BASE_URL}/laptop_2mb.png")
    print(f"Status: {response.status_code}")
    print(f"Content-Type: {response.headers.get('Content-Type')}")
    print(f"Content-Disposition: {response.headers.get('Content-Disposition')}")
    print(f"Content-Length: {response.headers.get('Content-Length')}")
    assert response.status_code == 200
    assert response.headers.get('Content-Type') == 'application/octet-stream'
    assert 'attachment; filename="laptop_2mb.png"' in response.headers.get('Content-Disposition', '')
    # PNG file should be around 2MB (2,000,000+ bytes)
    content_length = int(response.headers.get('Content-Length', 0))
    assert content_length > 1900000, f"Expected ~2MB, got {content_length} bytes"
    print("✓ PASSED")

def test_get_large_png_image():
    print("\n[TEST] GET /laptop_3mb.png (Large PNG - 3MB)")
    response = requests.get(f"{BASE_URL}/laptop_3mb.png")
    print(f"Status: {response.status_code}")
    print(f"Content-Type: {response.headers.get('Content-Type')}")
    print(f"Content-Disposition: {response.headers.get('Content-Disposition')}")
    print(f"Content-Length: {response.headers.get('Content-Length')}")
    assert response.status_code == 200
    assert response.headers.get('Content-Type') == 'application/octet-stream'
    assert 'attachment; filename="laptop_3mb.png"' in response.headers.get('Content-Disposition', '')
    # PNG file should be around 3MB (2,800,000+ bytes)
    content_length = int(response.headers.get('Content-Length', 0))
    assert content_length > 2700000, f"Expected ~2.8MB, got {content_length} bytes"
    print("✓ PASSED")

def test_get_jpeg_image():
    print("\n[TEST] GET /laptop_1mb.jpeg (JPEG download)")
    response = requests.get(f"{BASE_URL}/laptop_1mb.jpeg")
    print(f"Status: {response.status_code}")
    print(f"Content-Type: {response.headers.get('Content-Type')}")
    print(f"Content-Disposition: {response.headers.get('Content-Disposition')}")
    print(f"Content-Length: {response.headers.get('Content-Length')}")
    assert response.status_code == 200
    assert response.headers.get('Content-Type') == 'application/octet-stream'
    assert 'attachment; filename="laptop_1mb.jpeg"' in response.headers.get('Content-Disposition', '')
    # JPEG file should be around 1MB (1,000,000+ bytes)
    content_length = int(response.headers.get('Content-Length', 0))
    assert content_length > 900000, f"Expected ~1MB, got {content_length} bytes"
    print("✓ PASSED")

def test_get_large_jpeg_image():
    print("\n[TEST] GET /laptop_2.5mb.jpeg (Large JPEG - 2.5MB)")
    response = requests.get(f"{BASE_URL}/laptop_2.5mb.jpeg")
    print(f"Status: {response.status_code}")
    print(f"Content-Type: {response.headers.get('Content-Type')}")
    print(f"Content-Disposition: {response.headers.get('Content-Disposition')}")
    print(f"Content-Length: {response.headers.get('Content-Length')}")
    assert response.status_code == 200
    assert response.headers.get('Content-Type') == 'application/octet-stream'
    assert 'attachment; filename="laptop_2.5mb.jpeg"' in response.headers.get('Content-Disposition', '')
    # JPEG file should be around 2.5MB (2,400,000+ bytes)
    content_length = int(response.headers.get('Content-Length', 0))
    assert content_length > 2300000, f"Expected ~2.4MB, got {content_length} bytes"
    print("✓ PASSED")

def test_get_404():
    print("\n[TEST] GET /nonexistent.html (404)")
    response = requests.get(f"{BASE_URL}/nonexistent.html")
    print(f"Status: {response.status_code}")
    assert response.status_code == 404
    print("✓ PASSED")

def test_post_json():
    print("\n[TEST] POST /upload (JSON)")
    with open(os.path.abspath("post.json")) as f:
        data = json.load(f)
    response = requests.post(f"{BASE_URL}/upload", json=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    assert response.status_code == 201
    assert response.json()["status"] == "success"
    print("✓ PASSED")

def test_post_non_json():
    print("\n[TEST] POST /upload (non-JSON, should fail)")
    response = requests.post(f"{BASE_URL}/upload", 
                           data="plain text",
                           headers={"Content-Type": "text/plain"})
    print(f"Status: {response.status_code}")
    assert response.status_code == 415
    print("✓ PASSED")

def test_method_not_allowed():
    print("\n[TEST] PUT /index.html (405)")
    response = requests.put(f"{BASE_URL}/index.html")
    print(f"Status: {response.status_code}")
    assert response.status_code == 405
    print("✓ PASSED")

def test_path_traversal():
    print("\n[TEST] GET /../etc/passwd (403)")
    response = requests.get(f"{BASE_URL}/../etc/passwd")
    print(f"Status: {response.status_code}")
    assert response.status_code == 403
    print("✓ PASSED")

def test_host_mismatch():
    print("\n[TEST] Host header mismatch (403)")
    response = requests.get(f"{BASE_URL}/", headers={"Host": "evil.com"})
    print(f"Status: {response.status_code}")
    assert response.status_code == 403
    print("✓ PASSED")

def run_all_tests():
    print("="*50)
    print("HTTP SERVER TEST SUITE")
    print("="*50)
    
    tests = [
        test_get_root,
        test_get_html,
        test_get_binary_txt,
        test_get_png_image,
        test_get_large_png_image,
        test_get_jpeg_image,
        test_get_large_jpeg_image,
        test_get_404,
        test_post_json,
        test_post_non_json,
        test_method_not_allowed,
        test_path_traversal,
        test_host_mismatch
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            failed += 1
            print(f"✗ FAILED: {str(e)}")
    
    print("\n" + "="*50)
    print(f"RESULTS: {passed} passed, {failed} failed")
    print("="*50)

if __name__ == "__main__":
    run_all_tests()
