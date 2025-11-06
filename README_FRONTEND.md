# Sora Video Generation Manager - Frontend Interface

A web-based interface for managing Sora video generation with level management, user tracking, and video job monitoring.

## Features

- **Video Generation Form**: Create personalized videos with custom prompts and reference images
- **Level Management**: Define achievement levels with titles and children count requirements
- **User Management**: Track users and their current levels
- **Job Monitoring**: Real-time status updates for video generation jobs
- **Image Reference Support**: Upload reference images that are automatically resized to match video dimensions

## Setup

1. **Install Dependencies**:
```bash
pip install -r requirements.txt
```

2. **Set API Key**:
```bash
export OPENAI_API_KEY="your-api-key-here"
```

3. **Run the Application**:
```bash
python app.py
```

4. **Access the Interface**:
Open your browser and navigate to `http://localhost:5000`

## Usage

### Generating a Video

1. Select a user from the dropdown
2. Enter the level (number of children signed up)
3. Enter the title awarded for reaching that level
4. Enter or modify the prompt template (use `{name}` for the user's name)
5. (Optional) Upload a reference image
6. Select video size and duration
7. Click "Generate Video"

### Managing Levels

- View all configured levels in the "Levels Configuration" section
- Click "Add New Level" to create a new achievement level
- Levels define the number of children required and the title awarded

### Monitoring Jobs

- View all video generation jobs in the "Video Generation Jobs" section
- Jobs auto-refresh every 10 seconds
- Click "Refresh Status" to manually update
- Download completed videos using the "Download Video" button

## API Endpoints

### Video Generation
- `POST /api/videos/generate` - Generate a new video
  - Form data: user_id, level, title, prompt, reference_image (optional), size, seconds

### Jobs
- `GET /api/videos/jobs` - Get all video jobs
- `GET /api/videos/jobs/<id>` - Get specific job
- `GET /api/videos/download/<id>` - Download completed video

### Users
- `GET /api/users` - Get all users

### Levels
- `GET /api/levels` - Get all levels
- `POST /api/levels` - Create new level
- `PUT /api/levels/<id>` - Update level

## Dummy Data

The application includes pro forma dummy data:

**Users:**
- Sarah, Daniel, Priya, Amélie, Owen, Shauna

**Levels:**
- Level 1: Novice (0 children)
- Level 2: Apprentice (5 children)
- Level 3: Atelier Initiate (10 children)
- Level 4: Senior Artisan (25 children)
- Level 5: Master Perfumer (50 children)

## Production Integration

This frontend is designed to be integrated into your production backend:

1. **Database Integration**: Replace `DUMMY_DATA` dictionary with database queries
2. **Authentication**: Add user authentication and authorization
3. **Task Queue**: Replace threading with Celery or similar for background video processing
4. **File Storage**: Use cloud storage (S3, etc.) for uploaded images and generated videos
5. **Error Handling**: Add comprehensive error handling and logging
6. **Webhooks**: Add webhook support for job status updates

## File Structure

```
.
├── app.py                 # Flask application
├── templates/
│   └── index.html        # Main interface template
├── static/
│   ├── css/
│   │   └── style.css    # Styling
│   └── js/
│       └── main.js      # Frontend JavaScript
├── uploads/             # Uploaded reference images
└── renders/             # Generated videos
```

## Notes

- Reference images are automatically resized to match the selected video dimensions
- Video generation runs in background threads (use Celery in production)
- Maximum file upload size is 16MB
- Supported image formats: PNG, JPG, JPEG, GIF

