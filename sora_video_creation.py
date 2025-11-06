# pip install openai python-dotenv requests

import os, time, json, urllib.request
import requests
from openai import OpenAI

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv is optional

api_key = os.environ.get("OPENAI_API_KEY")
if not api_key:
    raise ValueError("OPENAI_API_KEY environment variable is not set. Please set it or create a .env file.")

# Use OpenAI client for proper API routing
client = OpenAI(api_key=api_key)
BASE_URL = "https://api.openai.com/v1"
HEADERS = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}



NAMES = ["Sarah", "Daniel", "Priya", "Amélie", "Owen"]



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



def make_prompt(name: str) -> str:

    return TEMPLATE.format(name=name)



def create_job(name: str, image_path: str = None):

    prompt = make_prompt(name)

    # Create video generation job via API
    # Based on OpenAI documentation: https://platform.openai.com/docs/guides/video-generation
    # Endpoint: POST /v1/videos
    payload = {
        "model": "sora-2",
        "prompt": prompt,
        "size": "1280x720",  # 16:9 aspect ratio (720p) - supported: '720x1280', '1280x720', '1024x1792', '1792x1024'
        "seconds": "12"  # duration in seconds; API accepts '4', '8', or '12' (max 12 seconds)
    }
    
    # If image reference is provided, add it to the payload
    if image_path and os.path.exists(image_path):
        # Read image and encode as base64
        import base64
        with open(image_path, 'rb') as img_file:
            img_data = base64.b64encode(img_file.read()).decode('utf-8')
            # Try different possible parameter names for image reference
            # The API might use 'input_image', 'image', 'reference_image', etc.
            payload["input_image"] = f"data:image/jpeg;base64,{img_data}"
    
    # Use direct API call - the correct endpoint is /v1/videos
    try:
        response = requests.post(
            f"{BASE_URL}/videos",
            headers=HEADERS,
            json=payload,
            timeout=30
        )
        
        if response.status_code in (200, 201):
            return response.json()
        else:
            error_text = response.text
            print(f"API Error ({response.status_code}): {error_text}")
            response.raise_for_status()
    except requests.exceptions.RequestException as e:
        raise Exception(f"Failed to create video job: {e}\nResponse: {getattr(e.response, 'text', 'No response')}")



def wait_for(job_id: str, poll=4, timeout=900):

    start = time.time()

    while True:
        # Retrieve job status using GET /v1/videos/{job_id}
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

    os.makedirs(out_dir, exist_ok=True)

    job_id = job.get("id", "unknown")
    
    # Use name override if provided, otherwise try to extract from prompt
    if name_override:
        name = name_override
    else:
        prompt = job.get("prompt", "")
        name = f"scentwork_{job_id}"
        
        # Try to extract name from prompt if it contains a name
        for n in NAMES:
            if n in prompt:
                name = f"{n}_{job_id}"
                break

    path = os.path.join(out_dir, f"{name}.mp4")

    # Download video directly from /v1/videos/{job_id}/content endpoint
    response = requests.get(
        f"{BASE_URL}/videos/{job_id}/content",
        headers=HEADERS,
        stream=True
    )
    response.raise_for_status()
    
    # Write video content to file
    with open(path, 'wb') as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)

    return path



if __name__ == "__main__":

    for name in NAMES:

        job = create_job(name)

        job_id = job.get("id", "unknown")
        print(f"queued {name}: {job_id}")

        done = wait_for(job_id)

        status = done.get("status", "unknown")
        if status == "completed":

            path = download(done)

            print(f"✅ {name} → {path}")

        else:

            print(f"❌ {name} failed: {status}")


