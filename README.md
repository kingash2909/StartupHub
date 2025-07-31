# StartupHub - Startup Ecosystem Platform

A comprehensive platform connecting entrepreneurs, investors, and talent to build the future together.

## Features

- **Find Co-founders**: Connect with like-minded entrepreneurs
- **Secure Investment**: Present your startup to investors
- **Build Your Team**: Find talented team members
- **Showcase Startups**: Create compelling startup profiles
- **Network & Connect**: Build meaningful connections
- **Track Progress**: Monitor startup growth and performance

## Tech Stack

- **Backend**: Flask (Python)
- **Database**: SQLite (development) / PostgreSQL (production)
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Authentication**: Flask-Login
- **Deployment**: Render.com

## Local Development

1. Clone the repository:
```bash
git clone <your-repo-url>
cd StartupHub
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the application:
```bash
cd backend
python app.py
```

5. Open your browser and navigate to `http://localhost:5000`

## Deployment

### Deploy to Render.com (Recommended)

1. **Push to GitHub**:
   - Create a new repository on GitHub
   - Push your code to the repository

2. **Deploy on Render**:
   - Go to [render.com](https://render.com)
   - Sign up/Login with your GitHub account
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Use these settings:
     - **Name**: startuphub
     - **Environment**: Python 3
     - **Build Command**: `pip install -r requirements.txt`
     - **Start Command**: `cd backend && gunicorn app:app`
   - Click "Create Web Service"

3. **Environment Variables** (Optional):
   - Add `SECRET_KEY` for enhanced security
   - Add `DATABASE_URL` if using PostgreSQL

### Deploy to Heroku

1. Install Heroku CLI
2. Login to Heroku: `heroku login`
3. Create app: `heroku create your-app-name`
4. Push to Heroku: `git push heroku main`

### Deploy to Railway

1. Go to [railway.app](https://railway.app)
2. Connect your GitHub repository
3. Deploy automatically

## Project Structure

```
StartupHub/
├── backend/
│   ├── app.py              # Main Flask application
│   ├── models.py           # Database models
│   ├── config.py           # Configuration
│   ├── static/             # CSS, JS, images
│   │   ├── css/
│   │   ├── js/
│   │   └── images/
│   └── templates/          # HTML templates
│       ├── base.html
│       ├── index.html
│       ├── about.html
│       ├── startups.html
│       ├── jobs.html
│       ├── investors.html
│       └── ...
├── requirements.txt        # Python dependencies
├── Procfile               # Deployment configuration
├── render.yaml            # Render deployment config
└── README.md              # This file
```

## API Endpoints

- `GET /` - Homepage
- `GET /api/startups` - List startups
- `GET /api/jobs` - List job opportunities
- `GET /api/users` - List users (investors/founders)
- `POST /register` - User registration
- `POST /login` - User login
- `GET /dashboard` - User dashboard

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Commit your changes: `git commit -am 'Add feature'`
4. Push to the branch: `git push origin feature-name`
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For support, email hello@startuphub.com or create an issue on GitHub.