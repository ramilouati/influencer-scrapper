from django.shortcuts import render, get_object_or_404
from django.db.models import Q, Avg, Sum, Count, F
from django.utils import timezone
from datetime import timedelta
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.renderers import JSONRenderer
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
import json
from django_filters.rest_framework import DjangoFilterBackend
from .models import Creator, Video, PerformanceSnapshot, CompetitorAnalysis
from .serializers import (
    CreatorSerializer, CreatorDetailSerializer, VideoSerializer, VideoDetailSerializer,
    PerformanceSnapshotSerializer, CompetitorAnalysisSerializer, AnalyticsSummarySerializer,
    CreatorComparisonSerializer, SearchFilterSerializer
)


class CreatorViewSet(viewsets.ModelViewSet):
    """ViewSet for managing creators."""
    
    queryset = Creator.objects.all()
    serializer_class = CreatorSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['platform', 'is_competitor', 'is_active', 'is_verified']
    search_fields = ['username', 'display_name', 'bio']
    ordering_fields = ['followers_count', 'total_videos', 'total_views', 'average_engagement_rate', 'last_updated']
    ordering = ['-followers_count']
    renderer_classes = [JSONRenderer]
    
    def get_serializer_class(self):
        """Return appropriate serializer based on action."""
        if self.action == 'retrieve':
            return CreatorDetailSerializer
        return CreatorSerializer
    
    @action(detail=False, methods=['get'])
    def dashboard(self, request):
        """Get dashboard summary for creators."""
        # Get date range from query params
        days = int(request.query_params.get('days', 30))
        date_from = timezone.now() - timedelta(days=days)
        
        # Calculate summary metrics
        total_creators = Creator.objects.count()
        total_videos = Video.objects.filter(posted_at__gte=date_from).count()
        total_views = Video.objects.filter(posted_at__gte=date_from).aggregate(
            total=Sum('views'))['total'] or 0
        
        # Get top performing creators
        top_creators = Creator.objects.annotate(
            recent_views=Sum('videos__views', filter=Q(videos__posted_at__gte=date_from))
        ).filter(recent_views__gt=0).order_by('-recent_views')[:10]
        
        # Get viral videos
        viral_videos = Video.objects.filter(
            posted_at__gte=date_from,
            is_viral=True
        ).order_by('-views')[:10]
        
        # Platform distribution
        platform_distribution = Creator.objects.values('platform').annotate(
            count=Count('id')
        ).order_by('-count')
        
        # Recent activity
        recent_activity = Video.objects.filter(
            posted_at__gte=date_from
        ).select_related('creator').order_by('-posted_at')[:20]
        
        data = {
            'total_creators': total_creators,
            'total_videos': total_videos,
            'total_views': total_views,
            'average_engagement_rate': 0,  # Calculate if needed
            'top_performing_creators': CreatorSerializer(top_creators, many=True).data,
            'viral_videos': VideoSerializer(viral_videos, many=True).data,
            'platform_distribution': {item['platform']: item['count'] for item in platform_distribution},
            'recent_activity': VideoSerializer(recent_activity, many=True).data,
        }
        
        serializer = AnalyticsSummarySerializer(data)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def competitors(self, request):
        """Get all competitor creators."""
        competitors = Creator.objects.filter(is_competitor=True)
        serializer = self.get_serializer(competitors, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def top_performers(self, request):
        """Get top performing creators by various metrics."""
        metric = request.query_params.get('metric', 'views')
        limit = int(request.query_params.get('limit', 10))
        
        if metric == 'views':
            creators = Creator.objects.annotate(
                total_views=Sum('videos__views')
            ).filter(total_views__gt=0).order_by('-total_views')[:limit]
        elif metric == 'engagement':
            creators = Creator.objects.annotate(
                avg_engagement=Avg('videos__engagement_rate')
            ).filter(avg_engagement__gt=0).order_by('-avg_engagement')[:limit]
        elif metric == 'efficiency':
            creators = Creator.objects.annotate(
                views_per_follower=F('total_views') / F('followers_count')
            ).filter(followers_count__gt=0).order_by('-views_per_follower')[:limit]
        else:
            creators = Creator.objects.order_by('-followers_count')[:limit]
        
        serializer = self.get_serializer(creators, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def analytics(self, request, pk=None):
        """Get detailed analytics for a specific creator."""
        creator = self.get_object()
        
        # Get performance snapshots
        snapshots = creator.performance_snapshots.all()[:30]  # Last 30 snapshots
        
        # Get recent videos
        recent_videos = creator.videos.all()[:20]
        
        # Calculate growth trends
        if snapshots.count() >= 2:
            latest = snapshots.first()
            previous = snapshots[1]
            followers_growth = latest.followers_count - previous.followers_count
            views_growth = latest.total_views - previous.total_views
        else:
            followers_growth = 0
            views_growth = 0
        
        data = {
            'creator': CreatorSerializer(creator).data,
            'performance_snapshots': PerformanceSnapshotSerializer(snapshots, many=True).data,
            'recent_videos': VideoSerializer(recent_videos, many=True).data,
            'growth_metrics': {
                'followers_growth': followers_growth,
                'views_growth': views_growth,
            }
        }
        
        return Response(data)


class VideoViewSet(viewsets.ModelViewSet):
    """ViewSet for managing videos."""
    
    queryset = Video.objects.all()
    serializer_class = VideoSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['creator__platform', 'content_type', 'is_viral', 'creator__is_competitor']
    search_fields = ['caption', 'creator__username', 'creator__display_name']
    ordering_fields = ['views', 'likes', 'comments', 'shares', 'engagement_rate', 'posted_at']
    ordering = ['-posted_at']
    renderer_classes = [JSONRenderer]
    
    def get_serializer_class(self):
        if self.action == 'retrieve':
            return VideoDetailSerializer
        return VideoSerializer
    
    @action(detail=False, methods=['get'])
    def viral(self, request):
        """Get viral videos."""
        threshold = int(request.query_params.get('threshold', 10000))
        videos = Video.objects.filter(views__gte=threshold).order_by('-views')
        serializer = self.get_serializer(videos, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def trending(self, request):
        """Get trending videos based on recent engagement."""
        days = int(request.query_params.get('days', 7))
        date_from = timezone.now() - timedelta(days=days)
        
        videos = Video.objects.filter(
            posted_at__gte=date_from
        ).annotate(
            engagement_score=F('likes') + F('comments') + F('shares')
        ).order_by('-engagement_score')[:20]
        
        serializer = self.get_serializer(videos, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def by_creator(self, request):
        """Get videos by specific creator."""
        creator_id = request.query_params.get('creator_id')
        if creator_id:
            videos = Video.objects.filter(creator_id=creator_id)
            serializer = self.get_serializer(videos, many=True)
            return Response(serializer.data)
        return Response({'error': 'creator_id parameter required'}, status=400)


class PerformanceSnapshotViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for performance snapshots."""
    
    queryset = PerformanceSnapshot.objects.all()
    serializer_class = PerformanceSnapshotSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['creator__platform', 'creator__is_competitor']
    ordering_fields = ['snapshot_date', 'followers_count', 'total_views', 'average_engagement_rate']
    ordering = ['-snapshot_date']
    
    @action(detail=False, methods=['get'])
    def trends(self, request):
        """Get performance trends over time."""
        creator_id = request.query_params.get('creator_id')
        days = int(request.query_params.get('days', 90))
        date_from = timezone.now() - timedelta(days=days)
        
        if creator_id:
            snapshots = PerformanceSnapshot.objects.filter(
                creator_id=creator_id,
                snapshot_date__gte=date_from
            ).order_by('snapshot_date')
        else:
            snapshots = PerformanceSnapshot.objects.filter(
                snapshot_date__gte=date_from
            ).order_by('snapshot_date')
        
        serializer = self.get_serializer(snapshots, many=True)
        return Response(serializer.data)


class CompetitorAnalysisViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for competitor analysis."""
    
    queryset = CompetitorAnalysis.objects.all()
    serializer_class = CompetitorAnalysisSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['creator__platform']
    ordering_fields = ['analyzed_at', 'followers_rank', 'views_rank', 'engagement_rank']
    ordering = ['-analyzed_at']
    
    @action(detail=False, methods=['get'])
    def comparison(self, request):
        """Compare multiple competitors."""
        creator_ids = request.query_params.getlist('creator_ids')
        if not creator_ids:
            return Response({'error': 'creator_ids parameter required'}, status=400)
        
        creators = Creator.objects.filter(id__in=creator_ids)
        analyses = CompetitorAnalysis.objects.filter(
            creator__in=creators
        ).order_by('-analyzed_at')
        
        # Calculate comparison metrics
        comparison_data = {
            'creators': CreatorSerializer(creators, many=True).data,
            'analyses': CompetitorAnalysisSerializer(analyses, many=True).data,
            'comparison_metrics': {},
            'rankings': {},
            'insights': []
        }
        
        return Response(comparison_data)


class AnalyticsViewSet(viewsets.ViewSet):
    """ViewSet for analytics and insights."""
    
    @action(detail=False, methods=['get'])
    def insights(self, request):
        """Get general insights and trends."""
        # Get date range
        days = int(request.query_params.get('days', 30))
        date_from = timezone.now() - timedelta(days=days)
        
        # Content performance insights
        content_performance = Video.objects.filter(
            posted_at__gte=date_from
        ).values('content_type').annotate(
            avg_views=Avg('views'),
            avg_engagement=Avg('engagement_rate'),
            count=Count('id')
        ).order_by('-avg_views')
        
        # Platform insights
        platform_insights = Creator.objects.values('platform').annotate(
            avg_followers=Avg('followers_count'),
            avg_engagement=Avg('videos__engagement_rate'),
            total_creators=Count('id')
        )
        
        # Growth insights
        growth_insights = PerformanceSnapshot.objects.filter(
            snapshot_date__gte=date_from
        ).aggregate(
            avg_followers_growth=Avg('followers_growth'),
            avg_views_growth=Avg('views_growth')
        )
        
        data = {
            'content_performance': content_performance,
            'platform_insights': platform_insights,
            'growth_insights': growth_insights,
            'period_days': days
        }
        
        return Response(data)
    
    @action(detail=False, methods=['get'])
    def search(self, request):
        """Search and filter creators and videos."""
        serializer = SearchFilterSerializer(data=request.query_params)
        if not serializer.is_valid():
            return Response(serializer.errors, status=400)
        
        data = serializer.validated_data
        
        # Build query for creators
        creator_query = Q()
        if data.get('platform'):
            creator_query &= Q(platform=data['platform'])
        if data.get('min_followers'):
            creator_query &= Q(followers_count__gte=data['min_followers'])
        if data.get('max_followers'):
            creator_query &= Q(followers_count__lte=data['max_followers'])
        if data.get('is_competitor') is not None:
            creator_query &= Q(is_competitor=data['is_competitor'])
        if data.get('search_query'):
            creator_query &= Q(
                Q(username__icontains=data['search_query']) |
                Q(display_name__icontains=data['search_query']) |
                Q(bio__icontains=data['search_query'])
            )
        
        creators = Creator.objects.filter(creator_query)
        
        # Apply sorting
        sort_by = data.get('sort_by', 'followers')
        sort_order = data.get('sort_order', 'desc')
        
        if sort_by == 'followers':
            creators = creators.order_by(f"{'-' if sort_order == 'desc' else ''}followers_count")
        elif sort_by == 'views':
            creators = creators.annotate(total_views=Sum('videos__views')).order_by(
                f"{'-' if sort_order == 'desc' else ''}total_views"
            )
        elif sort_by == 'engagement':
            creators = creators.annotate(avg_engagement=Avg('videos__engagement_rate')).order_by(
                f"{'-' if sort_order == 'desc' else ''}avg_engagement"
            )
        elif sort_by == 'videos':
            creators = creators.annotate(video_count=Count('videos')).order_by(
                f"{'-' if sort_order == 'desc' else ''}video_count"
            )
        elif sort_by == 'recent':
            creators = creators.order_by(f"{'-' if sort_order == 'desc' else ''}last_updated")
        
        # Build query for videos
        video_query = Q()
        if data.get('content_type'):
            video_query &= Q(content_type=data['content_type'])
        if data.get('date_from'):
            video_query &= Q(posted_at__gte=data['date_from'])
        if data.get('date_to'):
            video_query &= Q(posted_at__lte=data['date_to'])
        
        videos = Video.objects.filter(video_query)
        
        # Apply creator filters to videos
        if creator_query:
            videos = videos.filter(creator_query)
        
        # Sort videos
        videos = videos.order_by('-posted_at')
        
        results = {
            'creators': CreatorSerializer(creators, many=True).data,
            'videos': VideoSerializer(videos, many=True).data,
            'total_creators': creators.count(),
            'total_videos': videos.count(),
            'filters_applied': data
        }
        
        return Response(results)


def dashboard_view(request):
    """Main dashboard view."""
    return render(request, 'analytics/dashboard.html')


def creator_detail_view(request, creator_id):
    """Creator detail view."""
    creator = get_object_or_404(Creator, id=creator_id)
    context = {'creator': creator}
    return render(request, 'analytics/creator_detail.html', context)


def competitor_analysis_view(request):
    """Competitor analysis view."""
    competitors = Creator.objects.filter(is_competitor=True)
    context = {'competitors': competitors}
    return render(request, 'analytics/competitor_analysis.html', context)


def add_creator_view(request):
    """View for adding creators page."""
    context = {
        'page_title': 'Add Creator'
    }
    return render(request, 'analytics/add_creator.html', context)


@api_view(['POST'])
@permission_classes([AllowAny])
@csrf_exempt
def scrape_url_api(request):
    """API endpoint to scrape creator data from URL."""
    try:
        data = json.loads(request.body)
        url = data.get('url', '').strip()
        create_snapshot = data.get('create_snapshot', False)
        
        if not url:
            return Response({
                'success': False,
                'error': 'URL is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Import here to avoid circular imports
        from scraping.url_scraper import URLScraper
        from scraping.data_processor import DataProcessor
        
        scraper = URLScraper()
        processor = DataProcessor()
        
        try:
            # Scrape data from URL
            profile_data = scraper.scrape_from_url(url)
            
            if 'error' in profile_data:
                return Response({
                    'success': False,
                    'error': profile_data['error']
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Save to database
            creator = processor.process_creator_data(profile_data)
            if not creator:
                return Response({
                    'success': False,
                    'error': 'Failed to save creator data'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
            # Create performance snapshot if requested
            if create_snapshot:
                processor.create_performance_snapshot(creator)
            
            # Return success response
            serializer = CreatorSerializer(creator)
            return Response({
                'success': True,
                'creator': serializer.data,
                'message': f'Successfully added {creator.username}'
            })
            
        finally:
            scraper.close()
            
    except json.JSONDecodeError:
        return Response({
            'success': False,
            'error': 'Invalid JSON data'
        }, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
