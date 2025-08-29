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
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
import logging

logger = logging.getLogger(__name__)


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


def creators_view(request):
    """Creators list view."""
    creators = Creator.objects.all().order_by('-last_updated')
    context = {
        'creators': creators
    }
    return render(request, 'analytics/creators.html', context)


def competitor_analysis_view(request):
    """Competitor analysis view."""
    competitors = Creator.objects.filter(is_competitor=True).order_by('-last_updated')
    context = {
        'competitors': competitors
    }
    return render(request, 'analytics/competitor_analysis.html', context)


def add_creator_view(request):
    """View for adding creators page."""
    context = {
        'page_title': 'Add Creator'
    }
    return render(request, 'analytics/add_creator.html', context)


def video_analytics_view(request):
    """Video analytics dashboard view."""
    return render(request, 'analytics/video_analytics.html')


@api_view(['POST'])
@permission_classes([AllowAny])
@csrf_exempt
def scrape_url_api(request):
    """API endpoint to scrape creator data from URL."""
    try:
        data = request.data
        url = data.get('url', '').strip()
        create_snapshot = data.get('create_snapshot', False)
        mark_as_competitor = data.get('mark_as_competitor', False)
        
        if not url:
            return Response({
                'success': False,
                'error': 'URL is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Use URLScraper directly for reliable scraping
        try:
            from scraping.url_scraper import URLScraper
            from scraping.data_processor import DataProcessor
            
            # Create scraper and processor instances
            scraper = URLScraper()
            processor = DataProcessor()
            
            # Scrape data directly
            logger.info(f"Starting direct scraping for URL: {url}")
            profile_data = scraper.scrape_from_url(url)
            
            logger.info(f"Scraping results: {profile_data}")
            
            # Check if we have captcha detection or errors
            if profile_data.get('captcha_detected') or 'error' in profile_data:
                error_msg = profile_data.get('error', 'Captcha or verification page detected')
                return Response({
                    'success': False,
                    'error': error_msg,
                    'captcha_detected': profile_data.get('captcha_detected', False)
                }, status=status.HTTP_400_BAD_REQUEST)
            
            # Save to database using the processor
            creator = processor.process_creator_data(profile_data)
            if not creator:
                return Response({
                    'success': False,
                    'error': 'Failed to save creator data'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
            # Mark as competitor if requested
            if mark_as_competitor:
                creator.is_competitor = True
                creator.save()
            
            # Create performance snapshot if requested
            if create_snapshot:
                snapshot = processor.create_performance_snapshot(creator)
                if snapshot:
                    logger.info(f"Created performance snapshot for {creator.username}")
            
            # Return success response with the actual scraped data
            serializer = CreatorSerializer(creator)
            return Response({
                'success': True,
                'creator': serializer.data,
                'message': f'Successfully added {creator.username}',
                'scraped_data': {
                    'platform': profile_data.get('platform', creator.platform),
                    'followers_count': profile_data.get('followers_count', creator.followers_count),
                    'posts_count': profile_data.get('posts_count', creator.posts_count),
                    'is_verified': profile_data.get('is_verified', creator.is_verified),
                    'is_private': profile_data.get('is_private', creator.is_private)
                }
            })
            
        except Exception as e:
            logger.error(f"Error during direct scraping: {str(e)}")
            return Response({
                'success': False,
                'error': f'Scraping failed: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
    except Exception as e:
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([AllowAny])
@csrf_exempt
def create_creator_api(request):
    """API endpoint to manually create a creator."""
    try:
        data = json.loads(request.body)
        
        # Validate required fields
        username = data.get('username', '').strip()
        platform = data.get('platform', '').strip()
        
        if not username or not platform:
            return Response({
                'success': False,
                'error': 'Username and platform are required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Check if creator already exists
        if Creator.objects.filter(username=username, platform=platform).exists():
            return Response({
                'success': False,
                'error': f'Creator {username} already exists on {platform}'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Create creator data
        creator_data = {
            'username': username,
            'platform': platform,
            'display_name': data.get('display_name', ''),
            'bio': data.get('bio', ''),
            'followers_count': data.get('followers_count', 0),
            'following_count': data.get('following_count', 0),
            'is_verified': data.get('is_verified', False),
            'is_private': data.get('is_private', False),
            'is_active': data.get('is_active', True),
            'is_competitor': data.get('is_competitor', False),
            'profile_url': data.get('profile_url', f'https://www.{platform}.com/{username}'),
            'competitor_notes': data.get('competitor_notes', '')
        }
        
        # Create creator
        creator = Creator.objects.create(**creator_data)
        
        # Create performance snapshot
        from scraping.data_processor import DataProcessor
        processor = DataProcessor()
        processor.create_performance_snapshot(creator)
        
        # Return success response
        serializer = CreatorSerializer(creator)
        return Response({
            'success': True,
            'creator': serializer.data,
            'message': f'Successfully created {creator.username}'
        })
        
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


@api_view(['GET'])
@permission_classes([AllowAny])
def video_analytics_api(request):
    """Get video analytics and insights."""
    try:
        creator_id = request.GET.get('creator_id')
        platform = request.GET.get('platform')
        content_type = request.GET.get('content_type')
        date_from = request.GET.get('date_from')
        date_to = request.GET.get('date_to')
        
        # Build video queryset
        videos = Video.objects.select_related('creator')
        
        if creator_id:
            videos = videos.filter(creator_id=creator_id)
        if platform:
            videos = videos.filter(creator__platform=platform)
        if content_type:
            videos = videos.filter(content_type=content_type)
        if date_from:
            videos = videos.filter(posted_at__gte=date_from)
        if date_to:
            videos = videos.filter(posted_at__lte=date_to)
        
        # Get analytics
        total_videos = videos.count()
        total_views = videos.aggregate(Sum('views'))['views__sum'] or 0
        total_likes = videos.aggregate(Sum('likes'))['likes__sum'] or 0
        total_comments = videos.aggregate(Sum('comments'))['comments__sum'] or 0
        total_shares = videos.aggregate(Sum('shares'))['shares__sum'] or 0
        
        # Top performing videos
        top_videos = videos.order_by('-views')[:10]
        top_videos_data = []
        for video in top_videos:
            top_videos_data.append({
                'id': video.id,
                'platform_video_id': video.platform_video_id,
                'caption': video.caption[:100] + '...' if len(video.caption) > 100 else video.caption,
                'content_type': video.content_type,
                'views': video.views,
                'likes': video.likes,
                'comments': video.comments,
                'shares': video.shares,
                'engagement_rate': float(video.engagement_rate),
                'posted_at': video.posted_at.isoformat(),
                'creator_username': video.creator.username,
                'creator_platform': video.creator.platform,
                'is_viral': video.is_viral,
                'views_per_follower': float(video.views_per_follower) if video.views_per_follower else 0
            })
        
        # Engagement analysis
        engagement_rates = videos.values_list('engagement_rate', flat=True)
        avg_engagement = sum(engagement_rates) / len(engagement_rates) if engagement_rates else 0
        
        # Content type distribution
        content_type_dist = videos.values('content_type').annotate(
            count=Count('id'),
            avg_views=Avg('views'),
            avg_engagement=Avg('engagement_rate')
        )
        
        # Viral videos
        viral_videos = videos.filter(is_viral=True).count()
        
        # Performance trends (last 30 days)
        from datetime import timedelta
        thirty_days_ago = timezone.now() - timedelta(days=30)
        recent_videos = videos.filter(posted_at__gte=thirty_days_ago)
        recent_avg_views = recent_videos.aggregate(Avg('views'))['views__avg'] or 0
        
        return Response({
            'success': True,
            'analytics': {
                'total_videos': total_videos,
                'total_views': total_views,
                'total_likes': total_likes,
                'total_comments': total_comments,
                'total_shares': total_shares,
                'average_views': total_views / total_videos if total_videos > 0 else 0,
                'average_engagement_rate': float(avg_engagement),
                'viral_videos_count': viral_videos,
                'recent_avg_views': float(recent_avg_views)
            },
            'top_videos': top_videos_data,
            'content_type_distribution': list(content_type_dist),
            'filters_applied': {
                'creator_id': creator_id,
                'platform': platform,
                'content_type': content_type,
                'date_from': date_from,
                'date_to': date_to
            }
        })
        
    except Exception as e:
        logger.error(f"Error in video analytics API: {str(e)}")
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def creator_videos_api(request, creator_id):
    """Get all videos for a specific creator."""
    try:
        creator = Creator.objects.get(id=creator_id)
        videos = creator.videos.all().order_by('-posted_at')
        
        # Pagination
        paginator = Paginator(videos, 20)
        page = request.GET.get('page', 1)
        
        try:
            videos_page = paginator.page(page)
        except (PageNotAnInteger, EmptyPage):
            videos_page = paginator.page(1)
        
        # Serialize videos
        videos_data = []
        for video in videos_page:
            videos_data.append({
                'id': video.id,
                'platform_video_id': video.platform_video_id,
                'caption': video.caption,
                'content_type': video.content_type,
                'video_url': video.video_url,
                'thumbnail_url': video.thumbnail_url,
                'views': video.views,
                'likes': video.likes,
                'comments': video.comments,
                'shares': video.shares,
                'saves': video.saves,
                'engagement_rate': float(video.engagement_rate),
                'duration': video.duration,
                'posted_at': video.posted_at.isoformat(),
                'hashtags': video.hashtags,
                'mentions': video.mentions,
                'is_viral': video.is_viral,
                'views_per_follower': float(video.views_per_follower) if video.views_per_follower else 0,
                'total_engagement': video.total_engagement
            })
        
        return Response({
            'success': True,
            'creator': {
                'id': creator.id,
                'username': creator.username,
                'platform': creator.platform,
                'followers_count': creator.followers_count,
                'posts_count': creator.posts_count
            },
            'videos': videos_data,
            'pagination': {
                'current_page': videos_page.number,
                'total_pages': videos_page.paginator.num_pages,
                'total_videos': videos_page.paginator.count,
                'has_next': videos_page.has_next(),
                'has_previous': videos_page.has_previous()
            }
        })
        
    except Creator.DoesNotExist:
        return Response({
            'success': False,
            'error': 'Creator not found'
        }, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        logger.error(f"Error in creator videos API: {str(e)}")
        return Response({
            'success': False,
            'error': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
