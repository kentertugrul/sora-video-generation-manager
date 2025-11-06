# Sora Video Generation Manager

A Flask-based web application for generating personalized Sora videos when users reach milestone achievement levels. Includes SMS notifications, video generation management, and a comprehensive web interface.

## Features

- 🎬 **Automated Video Generation**: Creates personalized Sora videos for achievement milestones
- 📱 **SMS Notifications**: Sends congratulatory messages to users and their onboarders
- 🎯 **12 Achievement Levels**: From "Atelier Initiate" (3 customers) to "Signature Laureate" (500 customers)
- 🖼️ **Reference Image Support**: Uses reference images/videos for consistent video style
- 📊 **Real-time Logging**: Comprehensive logging system with web interface
- 🔌 **RESTful API**: Easy integration with production backends

## Quick Start

### Prerequisites

- Python 3.8+
- OpenAI API key with Sora access
- (Optional) Twilio account for SMS notifications

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd individual-naming
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   
   Create a `.env` file in the project root:
   ```bash
   OPENAI_API_KEY=your_openai_api_key_here
   
   # Optional: For SMS notifications
   TWILIO_ACCOUNT_SID=your_twilio_account_sid
   TWILIO_AUTH_TOKEN=your_twilio_auth_token
   TWILIO_PHONE_NUMBER=+1234567890
   ```

   Or copy the example:
   ```bash
   cp .env.example .env
   # Then edit .env with your credentials
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

   Or use the convenience script:
   ```bash
   ./start_server.sh
   ```

5. **Access the web interface**
   
   Open your browser to: `http://localhost:5001`

## API Endpoints

### Milestone Notification Endpoint

**POST** `/api/milestone/notify`

Main endpoint for receiving milestone notifications from your production backend.

**Request Body:**
```json
{
  "customer_count": 10,
  "user": {
    "id": 123,
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+14155551234",
    "parent_id": 456
  }
}
```

**Response:**
```json
{
  "success": true,
  "message": "Milestone notification processed successfully",
  "video_job_id": "job_abc123",
  "sms_sent": true,
  "customer_count": 10,
  "title": "House Tastemaker",
  "user_name": "John Doe"
}
```

**Example cURL:**
```bash
curl -X POST http://localhost:5001/api/milestone/notify \
  -H "Content-Type: application/json" \
  -d '{
    "customer_count": 10,
    "user": {
      "id": 123,
      "name": "John Doe",
      "email": "john@example.com",
      "phone": "+14155551234",
      "parent_id": 456
    }
  }'
```

### Other API Endpoints

- `GET /api/users` - Get all users
- `GET /api/users/<id>` - Get specific user
- `GET /api/levels` - Get all achievement levels
- `GET /api/prompts/<customer_count>` - Get prompt for customer count
- `GET /api/videos/jobs` - Get all video jobs
- `GET /api/videos/download/<job_id>` - Download completed video
- `GET /api/logs` - Get system logs

## Achievement Levels

| Customers | Title | Description |
|-----------|-------|-------------|
| 3 | Atelier Initiate | Quietly luxe; signals entry into a craft house |
| 5 | Essence Explorer | Discovery-forward, premium without hype |
| 10 | House Tastemaker | Puts them inside the fragrance house as a taste leader |
| 15 | Perfume Prodigy | Celebratory, talent-coded, still elegant |
| 20 | Essence Leader | Confers authority while staying brand-native |
| 30 | Signature Creator | Feels like they've arrived; ties to signature scent |
| 50 | Brand Alchemist | High-craft mystique; implies transformation |
| 75 | House Curator | Museum-of-taste energy; elevated stewardship |
| 100 | Legacy Perfumer | Signals enduring impact and mastery |
| 150 | Master of Accord | Deep perfumery knowledge, succinct and classy |
| 250 | House Laureate | Honors-level recognition within the house |
| 500 | Signature Laureate | Top-tier prestige; keeps the signature throughline |

## SMS Notifications

When a user reaches a milestone level, the system automatically:

1. **Sends SMS to the user**: Congratulatory message with link to their dashboard video
2. **Sends SMS to their onboarder**: Notification that someone they onboarded reached a milestone

SMS notifications work in two modes:

- **Dummy Mode** (default): Logs messages to console and system logs (no Twilio credentials needed)
- **Production Mode**: Sends real SMS via Twilio when credentials are configured

## Project Structure

```
.
├── app.py                      # Main Flask application
├── requirements.txt            # Python dependencies
├── .env.example               # Environment variables template
├── .gitignore                 # Git ignore rules
├── README.md                  # This file
├── templates/
│   └── index.html            # Web interface template
├── static/
│   ├── css/
│   │   └── style.css        # Styling
│   └── js/
│       └── main.js          # Frontend JavaScript
├── uploads/                  # Uploaded reference files
├── renders/                  # Generated videos
└── Reference images/         # Default reference images
```

## Integration Guide

### For Production Backend Integration

1. **Set up webhook/API call** in your backend to call `/api/milestone/notify` when a user reaches a milestone

2. **User data structure**: Ensure your user objects include:
   - `id`: Unique user identifier
   - `name`: User's full name
   - `email`: User's email address
   - `phone`: User's phone number (for SMS)
   - `parent_id`: ID of the user who onboarded them (optional)

3. **Customer count**: Pass the exact customer count (3, 5, 10, 15, 20, 30, 50, 75, 100, 150, 250, or 500)

4. **Video retrieval**: Once video is generated, retrieve it via:
   - `GET /api/videos/jobs` to check status
   - `GET /api/videos/download/<job_id>` to download when `status == "completed"`

### Example Integration Code

```python
import requests

def notify_milestone(user_data, customer_count):
    """Call the milestone notification endpoint."""
    url = "http://your-server:5001/api/milestone/notify"
    payload = {
        "customer_count": customer_count,
        "user": user_data
    }
    response = requests.post(url, json=payload)
    return response.json()
```

## Configuration

### Environment Variables

- `OPENAI_API_KEY` (required): Your OpenAI API key with Sora access
- `TWILIO_ACCOUNT_SID` (optional): Twilio account SID for SMS
- `TWILIO_AUTH_TOKEN` (optional): Twilio auth token
- `TWILIO_PHONE_NUMBER` (optional): Twilio phone number
- `PORT` (optional): Server port (default: 5001)

### Video Settings

Default video settings:
- **Size**: 1280x720 (16:9)
- **Duration**: 12 seconds
- **Model**: sora-2

These can be customized in the web interface or API calls.

## Development

### Running in Development Mode

```bash
python app.py
```

The server will start on `http://localhost:5001` with debug mode enabled.

### Testing the API

Use the provided web interface or test with curl/Postman:

```bash
# Test milestone notification
curl -X POST http://localhost:5001/api/milestone/notify \
  -H "Content-Type: application/json" \
  -d @test_payload.json
```

## Production Deployment

### Recommended Setup

1. **Use a production WSGI server** (e.g., Gunicorn):
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5001 app:app
   ```

2. **Replace in-memory storage** with a database:
   - Replace `DUMMY_DATA` with database queries
   - Use SQLAlchemy or your preferred ORM

3. **Use a task queue** for video processing:
   - Replace threading with Celery
   - Set up Redis/RabbitMQ as message broker

4. **Cloud storage** for videos:
   - Upload generated videos to S3/Cloud Storage
   - Update download endpoints to serve from cloud

5. **Environment variables**:
   - Use a secrets manager (AWS Secrets Manager, etc.)
   - Never commit `.env` files

## Troubleshooting

### Common Issues

1. **"OPENAI_API_KEY environment variable is not set"**
   - Ensure `.env` file exists with your API key
   - Or export the variable: `export OPENAI_API_KEY=your_key`

2. **Port 5000 already in use**
   - Default port is 5001 to avoid macOS AirPlay conflicts
   - Change with: `export PORT=5002`

3. **Video generation fails**
   - Check OpenAI API key has Sora access
   - Verify reference image exists and is valid
   - Check logs in the web interface

## License

[Your License Here]

## Support

For issues or questions, please open an issue on GitHub.
