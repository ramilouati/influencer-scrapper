# Influencer Analytics Platform

A comprehensive web-based analytics platform for tracking influencer performance on Instagram, TikTok, and YouTube, with detailed insights at both creator and video levels.

## 🚀 Features

### Core Analytics
- **Creator-Level Metrics**: Track growth, engagement, and performance over time
- **Video Performance**: Analyze individual content performance with detailed metrics
- **Competitor Tracking**: Monitor competitor activity and performance
- **Trend Analysis**: Identify patterns and trends in content performance

### Key Metrics Tracked
- Views per account (with date filters for trends)
- Top-performing videos ranked by absolute views and normalized by followers
- Engagement rates: likes, comments, shares, and overall engagement
- Video-to-views ratio (efficiency per creator)
- Posting frequency vs. performance correlation
- Growth trends and audience insights

### Platform Support
- Instagram (Posts, Reels, Stories)
- TikTok (Videos)
- YouTube (Videos)

## 🛠️ Technology Stack

- **Backend**: Django 5.1.2 + Django REST Framework
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Charts**: Chart.js for data visualization
- **UI Framework**: Bootstrap 5.3.0
- **Database**: SQLite (development) / PostgreSQL (production)
- **Icons**: Font Awesome 6.4.0

## 📁 Project Structure

```
influancer_analyser/
├── influencer_analytics/          # Main Django project
│   ├── settings.py               # Project settings
│   ├── urls.py                   # Main URL configuration
│   └── wsgi.py                   # WSGI configuration
├── analytics/                     # Main analytics app
│   ├── models.py                 # Data models
│   ├── views.py                  # API views and web views
│   ├── serializers.py            # API serializers
│   ├── admin.py                  # Django admin interface
│   └── urls.py                   # App URL configuration
├── templates/                     # HTML templates
│   ├── base.html                 # Base template
│   └── analytics/                # App-specific templates
│       └── dashboard.html        # Main dashboard
├── static/                       # Static files
│   ├── css/                      # Stylesheets
│   │   └── style.css            # Custom CSS
│   └── js/                       # JavaScript files
│       └── main.js              # Main JS utilities
├── manage.py                     # Django management script
├── requirements.txt              # Python dependencies
└── README.md                     # This file
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip (Python package installer)
- Chrome browser (for web scraping)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd influancer_analyser
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create superuser (optional)**
   ```bash
   python manage.py createsuperuser
   ```

6. **Create sample data (optional)**
   ```bash
   python manage.py create_sample_data --creators 10 --videos-per-creator 20
   ```

7. **Run the development server**
   ```bash
   python manage.py runserver
   ```

8. **Access the application**
   - Main app: http://localhost:8000/
   - Admin interface: http://localhost:8000/admin/
   - API endpoints: http://localhost:8000/api/

## 📊 API Endpoints

### Creators
- `GET /api/creators/` - List all creators
- `GET /api/creators/{id}/` - Get creator details
- `GET /api/creators/dashboard/` - Dashboard summary
- `GET /api/creators/competitors/` - List competitor creators
- `GET /api/creators/top_performers/` - Top performing creators
- `GET /api/creators/{id}/analytics/` - Creator analytics

### Videos
- `GET /api/videos/` - List all videos
- `GET /api/videos/{id}/` - Get video details
- `GET /api/videos/viral/` - Viral videos
- `GET /api/videos/trending/` - Trending videos
- `GET /api/videos/by_creator/` - Videos by creator

### Analytics
- `GET /api/analytics/insights/` - General insights
- `GET /api/analytics/search/` - Search and filter

### Performance Snapshots
- `GET /api/performance-snapshots/` - Performance data
- `GET /api/performance-snapshots/trends/` - Performance trends

### Competitor Analysis
- `GET /api/competitor-analyses/` - Competitor data
- `GET /api/competitor-analyses/comparison/` - Competitor comparison

## 🕷️ Web Scraping

The platform includes powerful web scraping capabilities to collect real data from Instagram and TikTok.

### Scraping Instagram Profiles
```bash
# Scrape specific Instagram profiles
python manage.py scrape_instagram username1 username2 --posts-limit 30

# With login credentials (for private profiles)
python manage.py scrape_instagram username1 --username your_ig_user --password your_ig_pass
```

### Scraping TikTok Profiles
```bash
# Scrape TikTok profiles
python manage.py scrape_tiktok username1 username2 --videos-limit 25
```

### Universal Scraping
```bash
# Scrape both platforms
python manage.py scrape_influencers --usernames instagram:user1 tiktok:user2

# Using configuration file
python manage.py scrape_influencers --config-file scraping_config.json
```

### Configuration File
Create a `scraping_config.json` file:
```json
{
  "platform": "both",
  "posts_limit": 20,
  "instagram_username": "your_username",
  "instagram_password": "your_password",
  "usernames": [
    "instagram:example_user1",
    "instagram:example_user2",
    "tiktok:example_user3",
    "tiktok:example_user4"
  ]
}
```

## 🎯 Usage Examples

### Adding a Creator
```python
from analytics.models import Creator

creator = Creator.objects.create(
    username='example_user',
    display_name='Example User',
    platform='instagram',
    followers_count=10000,
    is_competitor=False
)
```

### Adding a Video
```python
from analytics.models import Video
from datetime import datetime

video = Video.objects.create(
    creator=creator,
    platform_video_id='ig_123456',
    caption='Amazing content!',
    content_type='reel',
    views=5000,
    likes=250,
    comments=50,
    shares=25,
    posted_at=datetime.now()
)
```

### Querying Top Performers
```python
# Get top creators by views
top_creators = Creator.objects.annotate(
    total_views=Sum('videos__views')
).filter(total_views__gt=0).order_by('-total_views')[:10]

# Get viral videos
viral_videos = Video.objects.filter(is_viral=True).order_by('-views')
```

## 🔧 Configuration

### Environment Variables
Create a `.env` file in the project root:

```env
DEBUG=True
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///db.sqlite3
ALLOWED_HOSTS=localhost,127.0.0.1
```

### Database Configuration
The default configuration uses SQLite. For production, update `settings.py`:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'your_db_name',
        'USER': 'your_db_user',
        'PASSWORD': 'your_db_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

## 📈 Dashboard Features

### Key Metrics Cards
- Total Creators
- Total Videos
- Total Views
- Average Engagement Rate

### Interactive Charts
- Performance Trends (line chart)
- Platform Distribution (doughnut chart)
- Engagement Analysis (bar chart)

### Data Tables
- Top Performing Creators
- Viral Videos
- Recent Activity
- Competitor Analysis

## 🎨 Customization

### Styling
- Modify `static/css/style.css` for custom styles
- Update CSS variables in `:root` for theme colors
- Add custom animations and transitions

### JavaScript
- Extend `static/js/main.js` with additional utilities
- Use the provided API utilities for data operations
- Implement custom chart configurations

### Templates
- Extend `templates/base.html` for consistent layout
- Create new templates in `templates/analytics/`
- Customize dashboard components as needed

## 🚀 Deployment

### Production Checklist
- [ ] Set `DEBUG=False` in production
- [ ] Configure production database (PostgreSQL recommended)
- [ ] Set up static file serving (nginx + gunicorn)
- [ ] Configure environment variables
- [ ] Set up SSL/TLS certificates
- [ ] Configure backup strategies
- [ ] Set up monitoring and logging

### Docker Deployment
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
RUN python manage.py collectstatic --noinput

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "influencer_analytics.wsgi:application"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the documentation
- Review the code examples

## 🔮 Future Enhancements

- [ ] Real-time data updates
- [ ] Advanced analytics and ML insights
- [ ] Social media API integrations
- [ ] Automated reporting
- [ ] Team collaboration features
- [ ] Mobile app development
- [ ] Advanced competitor analysis tools
- [ ] Content optimization recommendations

---

**Built with ❤️ using Django and modern web technologies**
