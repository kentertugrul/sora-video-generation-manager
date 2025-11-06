#!/usr/bin/env python3
"""
Flask web application for managing Sora video generation.
Front-end interface for defining levels, titles, prompts, and reference images.
"""

from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for
import os
import json
import time
from datetime import datetime
from werkzeug.utils import secure_filename
import requests
from PIL import Image
import io
import logging
from collections import deque

# Twilio configuration (dummy mode for now)
TWILIO_ACCOUNT_SID = os.environ.get("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN = os.environ.get("TWILIO_AUTH_TOKEN", "")
TWILIO_PHONE_NUMBER = os.environ.get("TWILIO_PHONE_NUMBER", "")
SMS_DUMMY_MODE = not (TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN and TWILIO_PHONE_NUMBER)

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size (for videos)
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif', 'mp4', 'mov', 'avi', 'webm'}

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('renders', exist_ok=True)

# API Configuration
api_key = os.environ.get("OPENAI_API_KEY")
if not api_key:
    raise ValueError("OPENAI_API_KEY environment variable is not set.")

BASE_URL = "https://api.openai.com/v1"
HEADERS = {
    "Authorization": f"Bearer {api_key}",
    "Content-Type": "application/json"
}

# Dummy data - Pro forma users and levels
DUMMY_DATA = {
    "users": [
        {"id": 1, "name": "Sarah", "email": "sarah@example.com", "phone": "+14155551234", "level": 3, "title": "Atelier Initiate", "customers": 3, "parent_id": None},
        {"id": 2, "name": "Daniel", "email": "daniel@example.com", "phone": "+14155551235", "level": 6, "title": "Signature Creator", "customers": 30, "parent_id": 1},
        {"id": 3, "name": "Priya", "email": "priya@example.com", "phone": "+14155551236", "level": 2, "title": "Essence Explorer", "customers": 5, "parent_id": 1},
        {"id": 4, "name": "Amélie", "email": "amelie@example.com", "phone": "+14155551237", "level": 4, "title": "Perfume Prodigy", "customers": 15, "parent_id": 2},
        {"id": 5, "name": "Owen", "email": "owen@example.com", "phone": "+14155551238", "level": 1, "title": "Atelier Initiate", "customers": 3, "parent_id": None},
        {"id": 6, "name": "Shauna", "email": "shauna@example.com", "phone": "+14155551239", "level": 3, "title": "House Tastemaker", "customers": 10, "parent_id": 3},
    ],
    "levels": [
        {"level": 1, "children_count": 3, "title": "Atelier Initiate", "description": "Quietly luxe; signals entry into a craft house."},
        {"level": 2, "children_count": 5, "title": "Essence Explorer", "description": "Discovery-forward, premium without hype."},
        {"level": 3, "children_count": 10, "title": "House Tastemaker", "description": "Puts them inside the fragrance house as a taste leader."},
        {"level": 4, "children_count": 15, "title": "Perfume Prodigy", "description": "Celebratory, talent-coded, still elegant."},
        {"level": 5, "children_count": 20, "title": "Essence Leader", "description": "Confers authority while staying brand-native."},
        {"level": 6, "children_count": 30, "title": "Signature Creator", "description": "Feels like they've arrived; ties to signature scent."},
        {"level": 7, "children_count": 50, "title": "Brand Alchemist", "description": "High-craft mystique; implies transformation."},
        {"level": 8, "children_count": 75, "title": "House Curator", "description": "Museum-of-taste energy; elevated stewardship."},
        {"level": 9, "children_count": 100, "title": "Legacy Perfumer", "description": "Signals enduring impact and mastery."},
        {"level": 10, "children_count": 150, "title": "Master of Accord", "description": "Deep perfumery knowledge, succinct and classy."},
        {"level": 11, "children_count": 250, "title": "House Laureate", "description": "Honors-level recognition within the house."},
        {"level": 12, "children_count": 500, "title": "Signature Laureate", "description": "Top-tier prestige; keeps the signature throughline."},
    ],
    "prompts": {
        # Complete Sora prompt library for all 12 levels
        # Format: customer_count: {"prompt": "...", "reference_file": "path/to/file"}
        # Placeholders: {name} and {title} (converted from {{name}} and {{title}})
        # Default reference file for all levels
        "_default_reference": "Reference images/Screenshot 2025-11-06 at 14.01.51.png",
        
        3: {
            "prompt": """PROJECT: "{name} — {title}"

STYLE: Stylised 3-D animation; painterly PBR textures; soft-toon outlines; cinematic 24 fps; NO photorealism.

PALETTE: Ivory, brushed steel, soft gold.

SETTING: A small perfume atelier — flacons, sketches, warm afternoon light.

CHARACTERS:

• {name} — thoughtful, quietly proud, wry smile.

• MENTOR — calm British voice (off-screen).

CAMERA / LIGHTING:

Slow dolly in as {name} polishes a bottle. A brass nameplate reads "{title} — {name}". Gentle bloom on the floating perfume mist.

DIALOGUE:

MENTOR (off): "Congratulations, {name} — three customers already. You've officially joined the house."

{name} (looks up, amused): "Feels like I've been invited into a secret society that smells fantastic."

MENTOR (off): "Welcome, {title}."

VO / ON-SCREEN TEXT:

"{name} — {title}"

"Recognised for achieving three customers."

END CARD:

"Scentwork — Tiny forever > Big once."
""",
            "reference_file": "Reference images/Screenshot 2025-11-06 at 14.01.51.png"
        },
        
        5: {
            "prompt": """PROJECT: "{name} — {title}"

STYLE: Stylised 3-D; painterly travel-map aesthetic.

PALETTE: Warm parchment, sage, indigo.

SETTING: Map table with glowing perfume pins.

CHARACTER:

{name} — curious traveller.

CAMERA / LIGHT:

Overhead tilt, parallax drift.

DIALOGUE:

"Congratulations, {name} — five customers discovered, five new frontiers." (marks another glowing pin) "Every 'what are you wearing?' leads somewhere new."

VO / ON-SCREEN TEXT:

"{name} — {title}"

"Celebrated for reaching five customers."

END CARD:

"Scentwork — Everywhere is a storefront."
""",
            "reference_file": "Reference images/Screenshot 2025-11-06 at 14.01.51.png"
        },
        
        10: {
            "prompt": """PROJECT: "{name} — {title}"

STYLE: Stylised 3-D; editorial-chic showroom.

PALETTE: Charcoal, cream, brass.

SETTING: Boutique hall with glowing plinths.

CHARACTER:

{name} — poised, elegant.

DIALOGUE:

Guest (off): "Ten customers already?"

{name} (smiles): "Apparently, taste travels fast."

VO / ON-SCREEN TEXT:

"Congratulations, {name} — now a {title} with ten customers."

END CARD:

"Scentwork — Royalties not ranks."
""",
            "reference_file": "Reference images/Screenshot 2025-11-06 at 14.01.51.png"
        },
        
        15: {
            "prompt": """PROJECT: "{name} — {title}"

STYLE: Stylised 3-D; concert-hall metaphor.

PALETTE: Velvet red, gold.

SETTING: Small stage; perfume bottle spotlight.

CHARACTER:

{name} — playful virtuoso.

DIALOGUE:

(off) "Fifteen customers, {name} — that's quite a debut."

{name} (bows slightly): "Thank you — just warming up the orchestra."

VO / ON-SCREEN TEXT:

"{name} — {title}"

"Recognised for reaching fifteen customers."

END CARD:

"Scentwork — Tiny forever > Big once."
""",
            "reference_file": "Reference images/Screenshot 2025-11-06 at 14.01.51.png"
        },
        
        20: {
            "prompt": """PROJECT: "{name} — {title}"

STYLE: Stylised 3-D; loft network motif.

PALETTE: Slate, amber.

SETTING: Floating glowing-node network.

CHARACTER:

{name} — calm, visionary.

DIALOGUE:

{name}: "Twenty customers — that's twenty stories connected." (pause) "Leadership smells like momentum."

VO / ON-SCREEN TEXT:

"Congratulations, {name} — honoured as {title} for achieving twenty customers."

END CARD:

"Scentwork — First-touch for life."
""",
            "reference_file": "Reference images/Screenshot 2025-11-06 at 14.01.51.png"
        },
        
        30: {
            "prompt": """PROJECT: "{name} — {title}"

STYLE: Stylised 3-D; luxury atelier close-ups.

PALETTE: Black enamel, gold, cream.

SETTING: Labeling desk; personalised bottle animation.

CHARACTER:

{name} — composed, precise.

DIALOGUE:

{name}: "Thirty customers — thirty signatures wearing my story." (smiles) "That's how you build a legacy."

VO / ON-SCREEN TEXT:

"{name} — {title}"

"Celebrated for achieving thirty customers."

END CARD:

"Scentwork — Give beautifully. Earn effortlessly."
""",
            "reference_file": "Reference images/Screenshot 2025-11-06 at 14.01.51.png"
        },
        
        50: {
            "prompt": """PROJECT: "{name} — {title}"

STYLE: Stylised 3-D; luminous fragrance lab.

PALETTE: Opal, indigo, gold shimmer.

SETTING: Ingredients swirl into golden mist.

CHARACTER:

{name} — playful scientist.

DIALOGUE:

{name}: "Fifty customers — a perfect chemical reaction." (laughs) "Attention transmuted into royalties."

VO / ON-SCREEN TEXT:

"Congratulations, {name} — now a {title} with fifty customers."

END CARD:

"Scentwork — Royalties not ranks."
""",
            "reference_file": "Reference images/Screenshot 2025-11-06 at 14.01.51.png"
        },
        
        75: {
            "prompt": """PROJECT: "{name} — {title}"

STYLE: Stylised 3-D; gallery atmosphere.

PALETTE: Porcelain white, brass, charcoal.

SETTING: Exhibition of framed bottle labels.

CHARACTER:

{name} — cultured, witty.

DIALOGUE:

Patron (off): "Seventy-five patrons already?"

{name}: "Apparently good taste is contagious."

VO / ON-SCREEN TEXT:

"{name} — {title}"

"Recognised for curating seventy-five customers."

END CARD:

"Scentwork — Everywhere is a storefront."
""",
            "reference_file": "Reference images/Screenshot 2025-11-06 at 14.01.51.png"
        },
        
        100: {
            "prompt": """PROJECT: "{name} — {title}"

STYLE: Stylised 3-D; timeless atelier.

PALETTE: Warm walnut, antique brass.

SETTING: Ledger of glowing names.

CHARACTER:

{name} — reflective.

DIALOGUE:

{name}: "A hundred customers… and every one still wearing what we created."

VO / ON-SCREEN TEXT:

"Congratulations, {name} — honoured as {title} for reaching one hundred customers."

END CARD:

"Scentwork — Tiny forever > Big once."
""",
            "reference_file": "Reference images/Screenshot 2025-11-06 at 14.01.51.png"
        },
        
        150: {
            "prompt": """PROJECT: "{name} — {title}"

STYLE: Stylised 3-D; conductor's podium meets lab.

PALETTE: Onyx, platinum, soft white.

SETTING: Notes orbit into harmony.

CHARACTER:

{name} — quiet maestro.

DIALOGUE:

{name}: "One-hundred-fifty customers — perfect balance, perfect resonance."

VO / ON-SCREEN TEXT:

"{name} — {title}"

"Recognised for achieving 150 customers."

END CARD:

"Scentwork — First-touch for life."
""",
            "reference_file": "Reference images/Screenshot 2025-11-06 at 14.01.51.png"
        },
        
        250: {
            "prompt": """PROJECT: "{name} — {title}"

STYLE: Stylised 3-D; literary salon.

PALETTE: Ink blue, vellum, gold leaf.

SETTING: Reading desk; embossed certificate glows.

CHARACTER:

{name} — dry humour, warmth.

DIALOGUE:

{name}: "Two-hundred-fifty customers. Apparently, my words linger longer than my cologne."

VO / ON-SCREEN TEXT:

"Congratulations, {name} — acclaimed {title} for reaching 250 customers."

END CARD:

"Scentwork — Royalties not ranks."
""",
            "reference_file": "Reference images/Screenshot 2025-11-06 at 14.01.51.png"
        },
        
        500: {
            "prompt": """PROJECT: "{name} — {title}"

STYLE: Stylised 3-D; black-tie minimalism.

PALETTE: Black enamel, porcelain, fine gold.

SETTING: Quiet stage; single glowing bottle on plinth.

CHARACTER:

{name} — gracious, composed.

DIALOGUE:

{name}: "Five-hundred customers. One signature. Thank you for wearing the story."

VO / ON-SCREEN TEXT:

"{name} — {title}"

"Celebrated for achieving 500 customers."

END CARD:

"Scentwork — Give beautifully. Earn effortlessly."
""",
            "reference_file": "Reference images/Screenshot 2025-11-06 at 14.01.51.png"
        }
    },
    "video_jobs": [],
    "logs": deque(maxlen=500)  # Store last 500 log entries
}

def log_message(level, message, details=None):
    """Add a log entry to the logs deque."""
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "level": level,  # 'info', 'success', 'warning', 'error'
        "message": message,
        "details": details
    }
    DUMMY_DATA['logs'].append(log_entry)
    # Also print to console
    print(f"[{level.upper()}] {message}")

def send_sms_notification(phone_number: str, message: str, recipient_name: str = None):
    """Send SMS notification using Twilio (or dummy mode if not configured)."""
    try:
        if SMS_DUMMY_MODE:
            # Dummy mode - just log the message
            log_message('info', f'[DUMMY SMS] Would send to {phone_number}', {
                'recipient': recipient_name or 'Unknown',
                'phone': phone_number,
                'message': message
            })
            print(f"\n{'='*60}")
            print(f"DUMMY SMS NOTIFICATION")
            print(f"To: {phone_number} ({recipient_name or 'Unknown'})")
            print(f"Message: {message}")
            print(f"{'='*60}\n")
            return True
        else:
            # Real Twilio integration
            from twilio.rest import Client
            client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
            message_obj = client.messages.create(
                body=message,
                from_=TWILIO_PHONE_NUMBER,
                to=phone_number
            )
            log_message('success', f'SMS sent to {phone_number}', {
                'recipient': recipient_name or 'Unknown',
                'phone': phone_number,
                'message_sid': message_obj.sid
            })
            return True
    except Exception as e:
        error_msg = f'Failed to send SMS to {phone_number}: {str(e)}'
        log_message('error', error_msg, {
            'recipient': recipient_name or 'Unknown',
            'phone': phone_number,
            'error': str(e)
        })
        return False

def send_milestone_notifications(user_name: str, customer_count: int, title: str, user_id: int = None):
    """Send SMS notifications when someone reaches a milestone level."""
    # Find user in dummy data
    user = None
    if user_id:
        user = next((u for u in DUMMY_DATA['users'] if u['id'] == user_id), None)
    
    # If user not found by ID, try to find by name
    if not user:
        user = next((u for u in DUMMY_DATA['users'] if u['name'].lower() == user_name.lower()), None)
    
    if not user:
        log_message('warning', f'User not found for SMS notification: {user_name}', {
            'user_name': user_name,
            'customer_count': customer_count
        })
        return
    
    # Send congratulatory SMS to the person who reached the milestone
    user_phone = user.get('phone', '')
    if user_phone:
        user_message = f"🎉 Congratulations {user_name}! You've reached {customer_count} customers and earned the title '{title}'. A personalized congratulations video awaits you in your dashboard to share your achievement with the world!"
        send_sms_notification(user_phone, user_message, user_name)
    else:
        log_message('warning', f'No phone number found for user: {user_name}')
    
    # Find parent/onboarder and send notification
    parent_id = user.get('parent_id')
    if parent_id:
        parent = next((u for u in DUMMY_DATA['users'] if u['id'] == parent_id), None)
        if parent:
            parent_phone = parent.get('phone', '')
            if parent_phone:
                parent_message = f"🌟 Great news! {user_name}, someone you onboarded, has reached {customer_count} customers and earned the title '{title}'. Check your dashboard to see their achievement video!"
                send_sms_notification(parent_phone, parent_message, parent['name'])
            else:
                log_message('warning', f'No phone number found for parent: {parent["name"]}')
        else:
            log_message('warning', f'Parent not found for user: {user_name} (parent_id: {parent_id})')
    else:
        log_message('info', f'User {user_name} has no parent/onboarder (top-level user)')

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def is_video_file(filename):
    """Check if file is a video."""
    video_extensions = {'mp4', 'mov', 'avi', 'webm'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in video_extensions

def is_image_file(filename):
    """Check if file is an image."""
    image_extensions = {'png', 'jpg', 'jpeg', 'gif'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in image_extensions

def wait_for_video(job_id: str, poll=4, timeout=900):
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

def create_video_job(prompt: str, size: str = "1280x720", seconds: str = "12", reference_path: str = None):
    """Create a video generation job with optional image or video reference."""
    data = {
        "model": "sora-2",
        "prompt": prompt,
        "size": size,
        "seconds": seconds
    }
    
    files = {}
    if reference_path and os.path.exists(reference_path):
        filename = os.path.basename(reference_path)
        
        if is_image_file(filename):
            # Process image reference
            try:
                img = Image.open(reference_path)
                # Convert RGBA or other modes to RGB for JPEG compatibility
                if img.mode in ('RGBA', 'LA', 'P'):
                    # Create a white background for transparent images
                    rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                    if img.mode == 'P':
                        img = img.convert('RGBA')
                    rgb_img.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
                    img = rgb_img
                elif img.mode != 'RGB':
                    img = img.convert('RGB')
                
                target_size = tuple(map(int, size.split('x')))
                if img.size != target_size:
                    img = img.resize(target_size, Image.Resampling.LANCZOS)
                img_bytes = io.BytesIO()
                img.save(img_bytes, format='JPEG', quality=95)
                img_bytes.seek(0)
                files["input_reference"] = (filename, img_bytes, 'image/jpeg')
            except Exception as e:
                error_msg = f"Error processing image: {e}"
                print(error_msg)
                log_message('error', error_msg, {'reference_path': reference_path, 'error': str(e)})
                return None
        elif is_video_file(filename):
            # Process video reference
            try:
                with open(reference_path, 'rb') as video_file:
                    # Determine MIME type based on extension
                    ext = filename.rsplit('.', 1)[1].lower()
                    mime_types = {
                        'mp4': 'video/mp4',
                        'mov': 'video/quicktime',
                        'avi': 'video/x-msvideo',
                        'webm': 'video/webm'
                    }
                    mime_type = mime_types.get(ext, 'video/mp4')
                    
                    # Try input_reference for video (API might use same parameter)
                    # If that doesn't work, might need input_video or similar
                    files["input_reference"] = (filename, video_file, mime_type)
            except Exception as e:
                error_msg = f"Error processing video: {e}"
                print(error_msg)
                log_message('error', error_msg, {'reference_path': reference_path, 'error': str(e)})
                return None
        else:
            error_msg = f"Unsupported file type: {filename}"
            print(error_msg)
            log_message('error', error_msg, {'reference_path': reference_path, 'filename': filename})
            return None
    
    if files:
        headers_multipart = {"Authorization": HEADERS["Authorization"]}
        response = requests.post(
            f"{BASE_URL}/videos",
            headers=headers_multipart,
            data=data,
            files=files,
            timeout=30
        )
    else:
        response = requests.post(
            f"{BASE_URL}/videos",
            headers=HEADERS,
            json=data,
            timeout=30
        )
    
    if response.status_code in (200, 201):
        return response.json()
    else:
        error_msg = f"API Error ({response.status_code}): {response.text}"
        print(error_msg)
        try:
            error_details = response.json()
        except:
            error_details = {"text": response.text}
        log_message('error', f"Video job creation failed: {response.status_code}", {
            'status_code': response.status_code,
            'error_details': error_details,
            'prompt_length': len(prompt),
            'has_reference': reference_path is not None
        })
        return None

@app.route('/')
def index():
    """Main dashboard page."""
    log_message('info', 'Application accessed', {'page': 'index'})
    return render_template('index.html', 
                         users=DUMMY_DATA['users'],
                         levels=DUMMY_DATA['levels'],
                         jobs=DUMMY_DATA['video_jobs'])

@app.route('/api/users', methods=['GET'])
def get_users():
    """Get all users."""
    return jsonify(DUMMY_DATA['users'])

@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """Get a specific user."""
    user = next((u for u in DUMMY_DATA['users'] if u['id'] == user_id), None)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user)

@app.route('/api/levels', methods=['GET'])
def get_levels():
    """Get all levels."""
    return jsonify(DUMMY_DATA['levels'])

@app.route('/api/levels', methods=['POST'])
def create_level():
    """Create a new level."""
    data = request.json
    new_level = {
        "level": len(DUMMY_DATA['levels']) + 1,
        "children_count": data.get('children_count', 0),
        "title": data.get('title', ''),
        "description": data.get('description', '')
    }
    DUMMY_DATA['levels'].append(new_level)
    return jsonify(new_level), 201

@app.route('/api/levels/<int:level_id>', methods=['PUT'])
def update_level(level_id):
    """Update a level."""
    data = request.json
    for level in DUMMY_DATA['levels']:
        if level['level'] == level_id:
            level.update(data)
            return jsonify(level)
    return jsonify({"error": "Level not found"}), 404

@app.route('/api/prompts', methods=['GET'])
def get_prompts():
    """Get all prompts for levels."""
    return jsonify(DUMMY_DATA['prompts'])

@app.route('/api/prompts/<int:customer_count>', methods=['GET'])
def get_prompt(customer_count):
    """Get prompt for a specific customer count."""
    prompt_data = DUMMY_DATA['prompts'].get(customer_count)
    if not prompt_data:
        # Return default prompt if not found
        default_data = DUMMY_DATA['prompts'].get(3, {})
        if isinstance(default_data, dict):
            prompt_data = default_data
        else:
            # Legacy format - convert to new format
            default_ref = DUMMY_DATA['prompts'].get("_default_reference")
            prompt_data = {"prompt": default_data, "reference_file": default_ref}
    
    # Handle both old string format and new dict format
    if isinstance(prompt_data, str):
        default_ref = DUMMY_DATA['prompts'].get("_default_reference")
        prompt_data = {"prompt": prompt_data, "reference_file": default_ref}
    
    # Use default reference if none specified
    reference_file = prompt_data.get("reference_file")
    if not reference_file:
        reference_file = DUMMY_DATA['prompts'].get("_default_reference")
    
    return jsonify({
        "customer_count": customer_count,
        "prompt": prompt_data.get("prompt", ""),
        "reference_file": reference_file
    })

@app.route('/api/prompts/<int:customer_count>', methods=['PUT'])
def update_prompt(customer_count):
    """Update prompt for a specific customer count."""
    data = request.json
    prompt_text = data.get('prompt', '')
    
    # Get existing reference file if it exists, or use provided one (can be None to remove)
    existing_data = DUMMY_DATA['prompts'].get(customer_count, {})
    if isinstance(existing_data, dict):
        reference_file = existing_data.get('reference_file')
    else:
        reference_file = None
    
    # Allow updating reference_file via PUT (for removal)
    if 'reference_file' in data:
        reference_file = data.get('reference_file')
    
    DUMMY_DATA['prompts'][customer_count] = {
        "prompt": prompt_text,
        "reference_file": reference_file
    }
    
    log_message('success', f'Prompt updated for level: {customer_count} customers', {
        'customer_count': customer_count,
        'has_reference': reference_file is not None
    })
    
    return jsonify({
        "customer_count": customer_count,
        "prompt": prompt_text,
        "reference_file": reference_file
    })

@app.route('/api/prompts/<int:customer_count>/reference', methods=['POST'])
def upload_prompt_reference(customer_count):
    """Upload reference image/video for a specific customer count level."""
    if 'reference_file' not in request.files:
        return jsonify({"error": "No file provided"}), 400
    
    file = request.files['reference_file']
    if not file or not file.filename:
        return jsonify({"error": "No file selected"}), 400
    
    if not allowed_file(file.filename):
        return jsonify({"error": "File type not allowed"}), 400
    
    # Save file
    filename = secure_filename(file.filename)
    timestamp = int(time.time())
    filename = f"level_{customer_count}_{timestamp}_{filename}"
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(file_path)
    
    # Update prompt data with reference file
    if customer_count not in DUMMY_DATA['prompts']:
        DUMMY_DATA['prompts'][customer_count] = {"prompt": "", "reference_file": file_path}
    else:
        prompt_data = DUMMY_DATA['prompts'][customer_count]
        if isinstance(prompt_data, dict):
            prompt_data['reference_file'] = file_path
        else:
            # Convert old format to new
            DUMMY_DATA['prompts'][customer_count] = {
                "prompt": prompt_data,
                "reference_file": file_path
            }
    
    log_message('success', f'Reference file uploaded for level: {customer_count} customers', {
        'customer_count': customer_count,
        'filename': filename,
        'file_type': 'video' if is_video_file(filename) else 'image'
    })
    
    return jsonify({
        "customer_count": customer_count,
        "reference_file": file_path,
        "filename": filename
    })

@app.route('/api/videos/generate', methods=['POST'])
def generate_video():
    """Generate a video with the provided parameters."""
    try:
        data = request.form
        
        # Get parameters - support both user selection and manual entry
        user_id_str = data.get('user_id', '')
        manual_name = data.get('manual_name', '').strip()
        customer_count = int(data.get('level'))  # 'level' field contains customer count
        title = data.get('title', '')
        prompt_template = data.get('prompt', '')
        
        # Determine name and user info
        user = None
        user_name = manual_name
        
        if user_id_str:
            try:
                user_id = int(user_id_str)
                user = next((u for u in DUMMY_DATA['users'] if u['id'] == user_id), None)
                if user:
                    # Use user's name if manual name is not provided
                    if not manual_name:
                        user_name = user['name']
                    # Otherwise use manual name (allows override)
                    else:
                        user_name = manual_name
            except (ValueError, TypeError):
                pass  # Invalid user_id, use manual name
        
        if not user_name:
            return jsonify({"error": "Name is required. Please select a user or enter a name manually."}), 400
        
        # Get prompt for customer count
        level_prompt_data = DUMMY_DATA['prompts'].get(customer_count)
        
        # Handle both old string format and new dict format
        if isinstance(level_prompt_data, dict):
            level_prompt = level_prompt_data.get('prompt', '')
            reference_path = level_prompt_data.get('reference_file')
        elif isinstance(level_prompt_data, str):
            level_prompt = level_prompt_data
            reference_path = None
        else:
            level_prompt = None
            reference_path = None
        
        # Use level-specific prompt if available, otherwise use submitted template
        if level_prompt:
            prompt_template = level_prompt
        
        # Format prompt with name and title
        # Replace {name} if not already replaced, and {title} with the selected title
        prompt = prompt_template.replace('{name}', user_name).replace('{title}', title)
        
        # Use default reference if none specified for this level
        if not reference_path:
            reference_path = DUMMY_DATA['prompts'].get("_default_reference")
        
        # Reference file comes from level configuration, not user upload
        # Allow override if user uploads a reference (optional)
        if 'reference_image' in request.files:
            file = request.files['reference_image']
            if file and file.filename and allowed_file(file.filename):
                # User override - use uploaded file instead of level's reference
                filename = secure_filename(file.filename)
                timestamp = int(time.time())
                filename = f"{timestamp}_{filename}"
                reference_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(reference_path)
        
        # Create video job
        log_message('info', f'Creating video job for {user_name}', {
            'user_id': user_id_str if user_id_str else None,
            'manual_name': manual_name,
            'customer_count': customer_count,
            'title': title,
            'has_reference': reference_path is not None
        })
        
        job = create_video_job(
            prompt=prompt,
            size=data.get('size', '1280x720'),
            seconds=data.get('seconds', '12'),
            reference_path=reference_path
        )
        
        if not job:
            # Error already logged in create_video_job function
            return jsonify({"error": "Failed to create video job. Check logs for details."}), 500
        
        job_id = job.get("id")
        log_message('success', f'Video job created: {job_id}', {'user': user_name, 'job_id': job_id})
        
        # Send SMS notifications for milestone achievement
        # Check if this is a trigger level (any of the 12 achievement levels)
        trigger_levels = [3, 5, 10, 15, 20, 30, 50, 75, 100, 150, 250, 500]
        if customer_count in trigger_levels:
            log_message('info', f'Milestone reached: {customer_count} customers - sending SMS notifications', {
                'user_name': user_name,
                'customer_count': customer_count,
                'title': title
            })
            # Send notifications in background (non-blocking)
            import threading
            notification_thread = threading.Thread(
                target=send_milestone_notifications,
                args=(user_name, customer_count, title, int(user_id_str) if user_id_str else None)
            )
            notification_thread.daemon = True
            notification_thread.start()
        
        # Store job info
        job_info = {
            "id": len(DUMMY_DATA['video_jobs']) + 1,
            "job_id": job_id,
            "user_id": int(user_id_str) if user_id_str else None,
            "user_name": user_name,
            "level": customer_count,  # Store customer count, not level number
            "title": title,
            "status": "queued",
            "created_at": datetime.now().isoformat(),
            "video_path": None
        }
        DUMMY_DATA['video_jobs'].append(job_info)
        
        # Start background processing (in production, use a task queue)
        def process_video():
            try:
                log_message('info', f'Waiting for video job {job_id} to complete', {'user': user_name})
                completed_job = wait_for_video(job_id)
                status = completed_job.get("status", "unknown")
                
                if status == "completed":
                    log_message('info', f'Video job {job_id} completed, downloading...', {'user': user_name})
                    # Download video
                    response = requests.get(
                        f"{BASE_URL}/videos/{job_id}/content",
                        headers=HEADERS,
                        stream=True
                    )
                    response.raise_for_status()
                    
                    video_filename = f"{user_name}_{job_id[:12]}.mp4"
                    video_path = os.path.join('renders', video_filename)
                    
                    with open(video_path, 'wb') as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            f.write(chunk)
                    
                    job_info['status'] = 'completed'
                    job_info['video_path'] = video_path
                    log_message('success', f'Video generated and saved: {video_filename}', {
                        'user': user_name,
                        'path': video_path,
                        'job_id': job_id
                    })
                else:
                    job_info['status'] = status
                    log_message('warning', f'Video job {job_id} status: {status}', {'user': user_name})
            except Exception as e:
                job_info['status'] = 'failed'
                job_info['error'] = str(e)
                log_message('error', f'Video job {job_id} failed: {str(e)}', {'user': user_name, 'error': str(e)})
        
        # In production, use Celery or similar for background tasks
        import threading
        thread = threading.Thread(target=process_video)
        thread.daemon = True
        thread.start()
        
        return jsonify(job_info), 202
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/videos/jobs', methods=['GET'])
def get_video_jobs():
    """Get all video generation jobs."""
    return jsonify(DUMMY_DATA['video_jobs'])

@app.route('/api/videos/jobs/<int:job_id>', methods=['GET'])
def get_video_job(job_id):
    """Get a specific video job."""
    job = next((j for j in DUMMY_DATA['video_jobs'] if j['id'] == job_id), None)
    if not job:
        return jsonify({"error": "Job not found"}), 404
    return jsonify(job)

@app.route('/api/videos/download/<int:job_id>', methods=['GET'])
def download_video(job_id):
    """Download a completed video."""
    job = next((j for j in DUMMY_DATA['video_jobs'] if j['id'] == job_id), None)
    if not job:
        return jsonify({"error": "Job not found"}), 404
    
    if job['status'] != 'completed' or not job.get('video_path'):
        return jsonify({"error": "Video not ready"}), 400
    
    if not os.path.exists(job['video_path']):
        return jsonify({"error": "Video file not found"}), 404
    
    log_message('info', f'Video downloaded: {job.get("user_name")}', {'job_id': job_id})
    return send_file(job['video_path'], as_attachment=True)

@app.route('/api/logs', methods=['GET'])
def get_logs():
    """Get recent log entries."""
    limit = request.args.get('limit', 100, type=int)
    since = request.args.get('since')  # ISO timestamp
    
    logs = list(DUMMY_DATA['logs'])
    
    # Filter by timestamp if provided
    if since:
        try:
            since_dt = datetime.fromisoformat(since)
            logs = [log for log in logs if datetime.fromisoformat(log['timestamp']) > since_dt]
        except:
            pass
    
    # Return most recent logs, limited
    return jsonify(logs[-limit:])

@app.route('/api/logs/clear', methods=['POST'])
def clear_logs():
    """Clear all logs."""
    DUMMY_DATA['logs'].clear()
    log_message('info', 'Logs cleared')
    return jsonify({"status": "cleared"})

@app.route('/api/milestone/notify', methods=['POST'])
def notify_milestone():
    """
    API endpoint to receive user data and customer count when a milestone is reached.
    
    Expected JSON payload:
    {
        "customer_count": 10,
        "user": {
            "id": 123,
            "name": "John Doe",
            "email": "john@example.com",
            "phone": "+14155551234",
            "parent_id": 456,
            ... (any other user fields)
        }
    }
    
    Returns:
    {
        "success": true,
        "message": "Milestone notification processed",
        "video_job_id": "job_123",
        "sms_sent": true
    }
    """
    try:
        data = request.json
        
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        customer_count = data.get('customer_count')
        user_data = data.get('user', {})
        
        if not customer_count:
            return jsonify({"error": "customer_count is required"}), 400
        
        if not user_data:
            return jsonify({"error": "user data is required"}), 400
        
        user_name = user_data.get('name', 'Unknown')
        user_id = user_data.get('id')
        user_phone = user_data.get('phone', '')
        parent_id = user_data.get('parent_id')
        
        # Get the title for this customer count
        level_data = next((l for l in DUMMY_DATA['levels'] if l['children_count'] == customer_count), None)
        if not level_data:
            return jsonify({"error": f"No level found for {customer_count} customers"}), 404
        
        title = level_data.get('title', 'Unknown Title')
        
        # Get prompt for this customer count
        prompt_data = DUMMY_DATA['prompts'].get(customer_count)
        if not prompt_data:
            return jsonify({"error": f"No prompt found for {customer_count} customers"}), 404
        
        if isinstance(prompt_data, dict):
            prompt_template = prompt_data.get('prompt', '')
            reference_path = prompt_data.get('reference_file')
        else:
            prompt_template = prompt_data
            reference_path = DUMMY_DATA['prompts'].get("_default_reference")
        
        # Format prompt with user name and title
        prompt = prompt_template.replace('{name}', user_name).replace('{title}', title)
        
        # Use default reference if none specified
        if not reference_path:
            reference_path = DUMMY_DATA['prompts'].get("_default_reference")
        
        log_message('info', f'Milestone notification received for {user_name}', {
            'customer_count': customer_count,
            'user_id': user_id,
            'title': title
        })
        
        # Create video job
        job = create_video_job(
            prompt=prompt,
            size="1280x720",
            seconds="12",
            reference_path=reference_path
        )
        
        if not job:
            log_message('error', f'Failed to create video job for {user_name}')
            return jsonify({"error": "Failed to create video job"}), 500
        
        job_id = job.get("id")
        log_message('success', f'Video job created: {job_id}', {'user': user_name, 'job_id': job_id})
        
        # Store job info
        job_info = {
            "id": len(DUMMY_DATA['video_jobs']) + 1,
            "job_id": job_id,
            "user_id": user_id,
            "user_name": user_name,
            "level": customer_count,
            "title": title,
            "status": "queued",
            "created_at": datetime.now().isoformat(),
            "video_path": None
        }
        DUMMY_DATA['video_jobs'].append(job_info)
        
        # Send SMS notifications
        sms_sent = False
        try:
            send_milestone_notifications(user_name, customer_count, title, user_id)
            sms_sent = True
        except Exception as e:
            log_message('error', f'Failed to send SMS notifications: {str(e)}')
        
        # Start background processing
        def process_video():
            try:
                log_message('info', f'Waiting for video job {job_id} to complete', {'user': user_name})
                completed_job = wait_for_video(job_id)
                status = completed_job.get("status", "unknown")
                
                if status == "completed":
                    log_message('info', f'Video job {job_id} completed, downloading...', {'user': user_name})
                    response = requests.get(
                        f"{BASE_URL}/videos/{job_id}/content",
                        headers=HEADERS,
                        stream=True
                    )
                    response.raise_for_status()
                    
                    video_filename = f"{user_name}_{job_id[:12]}.mp4"
                    video_path = os.path.join('renders', video_filename)
                    
                    with open(video_path, 'wb') as f:
                        for chunk in response.iter_content(chunk_size=8192):
                            f.write(chunk)
                    
                    job_info['status'] = 'completed'
                    job_info['video_path'] = video_path
                    log_message('success', f'Video generated and saved: {video_filename}', {
                        'user': user_name,
                        'path': video_path,
                        'job_id': job_id
                    })
                else:
                    job_info['status'] = status
                    log_message('warning', f'Video job {job_id} status: {status}', {'user': user_name})
            except Exception as e:
                job_info['status'] = 'failed'
                job_info['error'] = str(e)
                log_message('error', f'Video job {job_id} failed: {str(e)}', {'user': user_name, 'error': str(e)})
        
        import threading
        thread = threading.Thread(target=process_video)
        thread.daemon = True
        thread.start()
        
        return jsonify({
            "success": True,
            "message": "Milestone notification processed successfully",
            "video_job_id": job_id,
            "sms_sent": sms_sent,
            "customer_count": customer_count,
            "title": title,
            "user_name": user_name
        }), 200
        
    except Exception as e:
        error_msg = f"Error processing milestone notification: {str(e)}"
        log_message('error', error_msg, {'error': str(e)})
        return jsonify({"error": error_msg}), 500

if __name__ == '__main__':
    # Use port 5001 to avoid conflict with macOS AirPlay Receiver on port 5000
    port = int(os.environ.get('PORT', 5001))
    log_message('info', f'Server starting on http://localhost:{port}')
    log_message('info', 'Sora Video Generation Manager initialized')
    print(f"🌐 Starting server on http://localhost:{port}")
    app.run(debug=True, host='0.0.0.0', port=port)

