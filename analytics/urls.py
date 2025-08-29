from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# API Router
router = DefaultRouter()
router.register(r'creators', views.CreatorViewSet)
router.register(r'videos', views.VideoViewSet)
router.register(r'performance-snapshots', views.PerformanceSnapshotViewSet)
router.register(r'competitor-analyses', views.CompetitorAnalysisViewSet)
router.register(r'analytics', views.AnalyticsViewSet, basename='analytics')

# Web Views
urlpatterns = [
    # Web views
    path('', views.dashboard_view, name='dashboard'),
    path('creators/', views.creators_view, name='creators'),
    path('creator/<int:creator_id>/', views.creator_detail_view, name='creator_detail'),
    path('competitors/', views.competitor_analysis_view, name='competitor_analysis'),
    path('add-creator/', views.add_creator_view, name='add_creator'),
    path('video-analytics/', views.video_analytics_view, name='video_analytics'),
    
    # API endpoints
    path('api/', include(router.urls)),
    path('api/scrape-url/', views.scrape_url_api, name='scrape_url_api'),
    path('api/create-creator/', views.create_creator_api, name='create_creator_api'),
    path('api/video-analytics/', views.video_analytics_api, name='video_analytics_api'),
    path('api/creators/<int:creator_id>/videos/', views.creator_videos_api, name='creator_videos_api'),
]
