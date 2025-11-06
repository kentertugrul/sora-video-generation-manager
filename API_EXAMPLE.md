# API Integration Examples

## Milestone Notification Endpoint

### Endpoint
`POST /api/milestone/notify`

### Description
This endpoint receives user data and customer count when a milestone is reached. It automatically:
- Generates a personalized Sora video
- Sends SMS notifications to the user and their onboarder
- Returns the video job ID for tracking

### Request

**URL:** `http://your-server:5001/api/milestone/notify`

**Headers:**
```
Content-Type: application/json
```

**Body:**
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

### Response

**Success (200):**
```json
{
  "success": true,
  "message": "Milestone notification processed successfully",
  "video_job_id": "job_abc123def456",
  "sms_sent": true,
  "customer_count": 10,
  "title": "House Tastemaker",
  "user_name": "John Doe"
}
```

**Error (400/404/500):**
```json
{
  "error": "Error message here"
}
```

## Code Examples

### Python

```python
import requests

def notify_milestone(user_data, customer_count):
    """Notify the system when a user reaches a milestone."""
    url = "http://localhost:5001/api/milestone/notify"
    payload = {
        "customer_count": customer_count,
        "user": user_data
    }
    
    try:
        response = requests.post(url, json=payload, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error calling milestone API: {e}")
        return None

# Example usage
user = {
    "id": 123,
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+14155551234",
    "parent_id": 456
}

result = notify_milestone(user, customer_count=10)
if result and result.get("success"):
    print(f"Video job created: {result['video_job_id']}")
```

### JavaScript/Node.js

```javascript
const axios = require('axios');

async function notifyMilestone(userData, customerCount) {
  const url = 'http://localhost:5001/api/milestone/notify';
  const payload = {
    customer_count: customerCount,
    user: userData
  };
  
  try {
    const response = await axios.post(url, payload);
    return response.data;
  } catch (error) {
    console.error('Error calling milestone API:', error.message);
    return null;
  }
}

// Example usage
const user = {
  id: 123,
  name: 'John Doe',
  email: 'john@example.com',
  phone: '+14155551234',
  parent_id: 456
};

notifyMilestone(user, 10)
  .then(result => {
    if (result && result.success) {
      console.log(`Video job created: ${result.video_job_id}`);
    }
  });
```

### cURL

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

### PHP

```php
<?php
function notifyMilestone($userData, $customerCount) {
    $url = 'http://localhost:5001/api/milestone/notify';
    $payload = [
        'customer_count' => $customerCount,
        'user' => $userData
    ];
    
    $ch = curl_init($url);
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_POST, true);
    curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode($payload));
    curl_setopt($ch, CURLOPT_HTTPHEADER, [
        'Content-Type: application/json'
    ]);
    
    $response = curl_exec($ch);
    $httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
    curl_close($ch);
    
    if ($httpCode === 200) {
        return json_decode($response, true);
    }
    
    return null;
}

// Example usage
$user = [
    'id' => 123,
    'name' => 'John Doe',
    'email' => 'john@example.com',
    'phone' => '+14155551234',
    'parent_id' => 456
];

$result = notifyMilestone($user, 10);
if ($result && $result['success']) {
    echo "Video job created: " . $result['video_job_id'];
}
?>
```

## Valid Customer Counts

The following customer counts trigger milestone videos:
- 3, 5, 10, 15, 20, 30, 50, 75, 100, 150, 250, 500

Any other value will return a 404 error.

## Checking Video Status

After calling the milestone endpoint, you can check video status:

```bash
# Get all jobs
GET /api/videos/jobs

# Get specific job
GET /api/videos/jobs/<job_id>

# Download completed video
GET /api/videos/download/<job_id>
```

## Error Handling

The API returns appropriate HTTP status codes:

- `200`: Success
- `400`: Bad request (missing required fields)
- `404`: Level/prompt not found for customer count
- `500`: Server error (video generation failed, etc.)

Always check the response status and handle errors appropriately in your integration.

