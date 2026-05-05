# ATS Lite — Job Application Tracking System

A full-stack Job Application System (ATS) built with Django + Django REST Framework.

---

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Apply migrations
```bash
python manage.py migrate
```

### 3. Create a superuser (for login)
```bash
python manage.py createsuperuser
```

### 4. Run the server
```bash
python manage.py runserver
```

Visit **http://127.0.0.1:8000** and log in with your superuser credentials.

---

## API Documentation

Base URL: `http://127.0.0.1:8000/api/`

### Jobs

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/jobs/` | List all jobs |
| POST | `/api/jobs/` | Create a new job |
| GET | `/api/jobs/{id}/` | Get job details |
| PUT/PATCH | `/api/jobs/{id}/` | Update a job |
| DELETE | `/api/jobs/{id}/` | Delete a job |
| POST | `/api/jobs/{id}/apply/` | Submit a candidate application |
| GET | `/api/jobs/{id}/candidates/` | Get candidates sorted by score |

#### Create Job — POST `/api/jobs/`
```json
{
  "title": "Backend Developer",
  "required_skills": ["Python", "Django", "SQL", "REST APIs"]
}
```

#### Apply for Job — POST `/api/jobs/{id}/apply/`
```json
{
  "candidate_name": "Jane Doe",
  "candidate_email": "jane@example.com",
  "skills": ["Python", "Django", "PostgreSQL"]
}
```
Supports multipart form data for resume upload.

#### Candidates Query Params
- `?score_min=50` — filter candidates with score ≥ 50%
- `?search=john` — search by candidate name
- `?page=1&page_size=10` — pagination

### Applications

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/applications/` | List all applications |
| GET | `/api/applications/{id}/` | Get application details |

### Notifications

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/notifications/` | List all notifications |
| PATCH | `/api/notifications/{id}/mark_read/` | Mark as read |
| PATCH | `/api/notifications/{id}/mark_unread/` | Mark as unread |
| PATCH | `/api/notifications/{id}/toggle_read/` | Toggle read status |
| PATCH | `/api/notifications/mark_all_read/` | Mark all as read |
| GET | `/api/notifications/unread_count/` | Get unread count |

---

## Skill Matching Logic

Score is calculated as:

```
score = (matched_skills / total_required_skills) × 100
```

- Matching is **case-insensitive**
- Candidates are **sorted by score descending**
- Score is stored in the database on application submission

---

## Frontend Pages

| Page | URL |
|------|-----|
| Login | `/login/` |
| Jobs Listing | `/jobs-ui/` |
| Candidates for a Job | `/candidates-ui/?job={id}` |
| Notifications | `/notifications-ui/` |
| Django Admin | `/admin/` |

---

## Features

- **Core:** Job CRUD, candidate applications, skill matching score, sorted candidates
- **Notifications:** Auto-created on application, mark read/unread, unread badge
- **Bonus:** Resume file upload, score filtering, name search, pagination
