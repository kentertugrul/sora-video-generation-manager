#!/usr/bin/env python3
"""
Generate a video for Shauna using an image reference.
Usage: python generate_shauna.py [image_path]
"""

import os
import sys
import time
import base64
import requests

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

api_key = os.environ.get("OPENAI_API_KEY")
if not api_key:
    raise ValueError("OPENAI_API_KEY environment variable is not set.")

BASE_URL = "https://api.openai.com/v1"
HEADERS = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

def wait_for(job_id: str, poll=4, timeout=900):
    """Wait for video job to complete."""
    start = time.time()
    while True:
        response = requests.get(
            f"{BASE_URL}/videos/{job_id}",
            headers=HEADERS
        )
        response.raise_for_status()
        job = response.json()
        status = job.get("status", "unknown")
        if status in ("completed", "failed", "canceled"):
            return job
        if time.time() - start > timeout:
            raise TimeoutError(f"Video job {job_id} timed out")
        time.sleep(poll)

def download(job, out_dir="renders", name_override=None):
    """Download completed video."""
    os.makedirs(out_dir, exist_ok=True)
    job_id = job.get("id", "unknown")
    name = name_override if name_override else f"video_{job_id}"
    path = os.path.join(out_dir, f"{name}.mp4")
    
    response = requests.get(
        f"{BASE_URL}/videos/{job_id}/content",
        headers=HEADERS,
        stream=True
    )
    response.raise_for_status()
    
    with open(path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)
    return path

# Use the original Atelier Initiate template
TEMPLATE = """PROJECT: "{name} — Atelier Initiate"

STYLE: Stylised 3-D animation only; painterly PBR textures; soft-toon outlines; cinematic 24 fps; NO photorealism.

PALETTE: Ivory, brushed steel, soft gold.

SETTING: A small perfume atelier—workbench with flacons and pencil sketches; late-afternoon sunlight through a frosted window. Faint golden perfume mist hangs in the air.



CHARACTERS:

• {name} — thoughtful, quietly proud, wry smile.

• MENTOR — calm British voice (off-screen only).



CAMERA / LIGHTING:

Slow dolly in as {name} polishes a bottle. A brass nameplate on the table reads: "Atelier Initiate — {name}".

Warm key light; gentle bloom on dust/mist motes.



DIALOGUE:

MENTOR (off): "Three customers already. How does it feel, {name}?"

{name} (looks up, small smile): "Like I've just joined a secret society that smells better than it should."

MENTOR (off): "You're not selling fragrance anymore. You're curating stories."

{name} (raises QR card): "Then let's make the next one unforgettable."



ON-SCREEN TEXT (final beat):

"{name} — Atelier Initiate"

"Crafted by IFF. Freed from constraint."



END CARD:

"Scentwork — Tiny forever > Big once."

"""

def create_shauna_video(image_path=None):
    """Generate a video for Shauna using the Atelier Initiate template, optionally with an image reference."""
    
    prompt = TEMPLATE.format(name="Shauna")
    
    # Prepare the request - use multipart/form-data for file upload
    print(f"Creating video job for Shauna...")
    
    # Build multipart form data
    files = {}
    data = {
        "model": "sora-2",
        "prompt": prompt,
        "size": "1280x720",
        "seconds": "12"
    }
    
    # Add image reference if provided
    if image_path and os.path.exists(image_path):
        print(f"Using image reference: {image_path}")
        # Resize image to match video resolution (1280x720)
        try:
            from PIL import Image
            import io
            img = Image.open(image_path)
            # Resize to match video dimensions
            target_size = (1280, 720)
            if img.size != target_size:
                print(f"Resizing image from {img.size} to {target_size}")
                img = img.resize(target_size, Image.Resampling.LANCZOS)
            # Convert to bytes
            img_bytes = io.BytesIO()
            img.save(img_bytes, format='JPEG')
            img_bytes.seek(0)
            files["input_reference"] = (os.path.basename(image_path), img_bytes, 'image/jpeg')
        except ImportError:
            print("Warning: PIL/Pillow not installed. Trying original image size...")
            files["input_reference"] = (os.path.basename(image_path), open(image_path, 'rb'), 'image/jpeg')
    elif image_path:
        print(f"Warning: Image path '{image_path}' not found. Generating without image reference.")
    
    # Use multipart/form-data when file is present, otherwise JSON
    if files:
        # Remove Content-Type header for multipart requests (requests will set it automatically)
        headers_multipart = {
            "Authorization": HEADERS["Authorization"]
        }
        response = requests.post(
            f"{BASE_URL}/videos",
            headers=headers_multipart,
            data=data,
            files=files,
            timeout=30
        )
        # Close the file
        for file_tuple in files.values():
            if hasattr(file_tuple[1], 'close'):
                file_tuple[1].close()
    else:
        response = requests.post(
            f"{BASE_URL}/videos",
            headers=HEADERS,
            json=data,
            timeout=30
        )
    
    if response.status_code not in (200, 201):
        error_text = response.text
        print(f"API Error ({response.status_code}): {error_text}")
        response.raise_for_status()
    
    job = response.json()
    job_id = job.get("id", "unknown")
    print(f"✅ Queued Shauna: {job_id}")
    
    # Wait for completion
    done = wait_for(job_id)
    
    status = done.get("status", "unknown")
    if status == "completed":
        # Include job ID in filename to avoid overwriting
        job_id_short = job_id.replace("video_", "")[:12]  # Use first 12 chars of ID
        path = download(done, name_override=f"Shauna_{job_id_short}")
        print(f"✅ Shauna → {path}")
        return path
    else:
        print(f"❌ Shauna failed: {status}")
        return None

if __name__ == "__main__":
    image_path = sys.argv[1] if len(sys.argv) > 1 else None
    create_shauna_video(image_path)

