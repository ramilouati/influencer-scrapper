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
    # API endpoints
    path('api/', include(router.urls)),
    
    # Web views
    path('', views.dashboard_view, name='dashboard'),
    path('creator/<int:creator_id>/', views.creator_detail_view, name='creator_detail'),
    path('competitors/', views.competitor_analysis_view, name='competitor_analysis'),
    path('add-creator/', views.add_creator_view, name='add_creator'),
    
    # API endpoints
    path('api/scrape-url/', views.scrape_url_api, name='scrape_url_api'),
]
