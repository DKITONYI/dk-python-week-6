import requests
import os
import hashlib
from urllib.parse import urlparse

def is_valid_image(response):
    """Check if response has a valid image content type."""
    content_type = response.headers.get("Content-Type", "")
    return content_type.startswith("image/")

def generate_file_hash(content):
    """Generate SHA256 hash for image content to detect duplicates."""
    return hashlib.sha256(content).hexdigest()

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    
    urls = input("Enter image URLs (comma separated): ").split(",")
    urls = [url.strip() for url in urls if url.strip()]
    
    os.makedirs("Fetched_Images", exist_ok=True)
    downloaded_hashes = set()
    
    for url in urls:
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            # Check headers
            if not is_valid_image(response):
                print(f"✗ Skipping {url} (Not an image)")
                continue
            
            # Check file size limit (10MB)
            size = int(response.headers.get("Content-Length", 0))
            if size > 10 * 1024 * 1024:  # 10 MB
                print(f"✗ Skipping {url} (File too large: {size} bytes)")
                continue
            
            # Extract filename
            parsed_url = urlparse(url)
            filename = os.path.basename(parsed_url.path) or "downloaded_image.jpg"
            filepath = os.path.join("Fetched_Images", filename)
            
            # Check duplicate via hash
            file_hash = generate_file_hash(response.content)
            if file_hash in downloaded_hashes:
                print(f"✗ Duplicate detected: {filename} (Skipping)")
                continue
            
            # Save image
            with open(filepath, 'wb') as f:
                f.write(response.content)
            
            downloaded_hashes.add(file_hash)
            
            print(f"✓ Successfully fetched: {filename}")
            print(f"✓ Image saved to {filepath}")
        
        except requests.exceptions.RequestException as e:
            print(f"✗ Connection error for {url}: {e}")
        except Exception as e:
            print(f"✗ An error occurred for {url}: {e}")
    
    print("\nConnection strengthened. Community enriched.")

if __name__ == "__main__":
    main()
