from rest_framework import serializers
from .models import Creator, Video, PerformanceSnapshot, CompetitorAnalysis


class CreatorSerializer(serializers.ModelSerializer):
    """Serializer for Creator model with calculated metrics."""
    
    total_videos = serializers.ReadOnlyField()
    total_views = serializers.ReadOnlyField()
    average_views = serializers.ReadOnlyField()
    average_engagement_rate = serializers.ReadOnlyField()
    views_per_follower = serializers.ReadOnlyField()
    
    class Meta:
        model = Creator
        fields = [
            'id', 'username', 'display_name', 'platform', 'profile_url', 
            'profile_picture', 'bio', 'followers_count', 'following_count',
            'posts_count', 'is_verified', 'is_private', 'is_active', 'is_competitor',
            'competitor_notes', 'first_tracked', 'last_updated',
            'total_videos', 'total_views', 'average_views', 
            'average_engagement_rate', 'views_per_follower'
        ]
        read_only_fields = ['id', 'first_tracked', 'last_updated']


class VideoSerializer(serializers.ModelSerializer):
    """Serializer for Video model."""
    
    creator_username = serializers.CharField(source='creator.username', read_only=True)
    creator_display_name = serializers.CharField(source='creator.display_name', read_only=True)
    creator_platform = serializers.CharField(source='creator.platform', read_only=True)
    views_per_follower = serializers.ReadOnlyField()
    total_engagement = serializers.ReadOnlyField()
    
    class Meta:
        model = Video
        fields = [
            'id', 'creator', 'creator_username', 'creator_display_name', 
            'creator_platform', 'platform_video_id', 'caption', 'content_type',
            'video_url', 'thumbnail_url', 'views', 'likes', 'comments', 
            'shares', 'saves', 'engagement_rate', 'duration', 'aspect_ratio',
            'posted_at', 'hashtags', 'mentions', 'is_viral', 'viral_threshold',
            'first_tracked', 'last_updated', 'views_per_follower', 'total_engagement'
        ]
        read_only_fields = [
            'id', 'engagement_rate', 'is_viral', 'first_tracked', 'last_updated'
        ]


class PerformanceSnapshotSerializer(serializers.ModelSerializer):
    """Serializer for PerformanceSnapshot model."""
    
    creator_username = serializers.CharField(source='creator.username', read_only=True)
    creator_platform = serializers.CharField(source='creator.platform', read_only=True)
    
    class Meta:
        model = PerformanceSnapshot
        fields = [
            'id', 'creator', 'creator_username', 'creator_platform', 'snapshot_date',
            'followers_count', 'following_count', 'total_videos', 'total_views',
            'average_views', 'average_engagement_rate', 'followers_growth',
            'views_growth', 'views_per_follower', 'videos_per_week', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class CompetitorAnalysisSerializer(serializers.ModelSerializer):
    """Serializer for CompetitorAnalysis model."""
    
    creator_username = serializers.CharField(source='creator.username', read_only=True)
    creator_platform = serializers.CharField(source='creator.platform', read_only=True)
    
    class Meta:
        model = CompetitorAnalysis
        fields = [
            'id', 'creator', 'creator_username', 'creator_platform', 'analyzed_at',
            'followers_rank', 'views_rank', 'engagement_rank', 'followers_growth_rate',
            'content_frequency', 'top_performing_content_type', 'best_posting_times',
            'strengths', 'weaknesses', 'opportunities', 'threats', 'notes'
        ]
        read_only_fields = ['id', 'analyzed_at']


class CreatorDetailSerializer(CreatorSerializer):
    """Detailed serializer for Creator with related videos."""
    
    videos = VideoSerializer(many=True, read_only=True)
    recent_performance = serializers.SerializerMethodField()
    
    class Meta(CreatorSerializer.Meta):
        fields = CreatorSerializer.Meta.fields + ['videos', 'recent_performance']
    
    def get_recent_performance(self, obj):
        """Get recent performance snapshots for the creator."""
        snapshots = obj.performance_snapshots.all()[:5]  # Last 5 snapshots
        return PerformanceSnapshotSerializer(snapshots, many=True).data


class VideoDetailSerializer(VideoSerializer):
    """Detailed serializer for Video with creator information."""
    
    creator_details = CreatorSerializer(source='creator', read_only=True)
    
    class Meta(VideoSerializer.Meta):
        fields = VideoSerializer.Meta.fields + ['creator_details']


class AnalyticsSummarySerializer(serializers.Serializer):
    """Serializer for analytics dashboard summary."""
    
    total_creators = serializers.IntegerField()
    total_videos = serializers.IntegerField()
    total_views = serializers.IntegerField()
    average_engagement_rate = serializers.FloatField()
    top_performing_creators = CreatorSerializer(many=True)
    viral_videos = VideoSerializer(many=True)
    platform_distribution = serializers.DictField()
    recent_activity = serializers.ListField()


class CreatorComparisonSerializer(serializers.Serializer):
    """Serializer for comparing multiple creators."""
    
    creators = CreatorSerializer(many=True)
    comparison_metrics = serializers.DictField()
    rankings = serializers.DictField()
    insights = serializers.ListField()


class SearchFilterSerializer(serializers.Serializer):
    """Serializer for search and filter parameters."""
    
    platform = serializers.ChoiceField(choices=Creator.PLATFORM_CHOICES, required=False)
    min_followers = serializers.IntegerField(required=False, min_value=0)
    max_followers = serializers.IntegerField(required=False, min_value=0)
    content_type = serializers.ChoiceField(choices=Video.CONTENT_TYPE_CHOICES, required=False)
    date_from = serializers.DateField(required=False)
    date_to = serializers.DateField(required=False)
    is_competitor = serializers.BooleanField(required=False)
    search_query = serializers.CharField(required=False, max_length=200)
    sort_by = serializers.ChoiceField(choices=[
        ('followers', 'Followers'),
        ('views', 'Total Views'),
        ('engagement', 'Engagement Rate'),
        ('videos', 'Number of Videos'),
        ('recent', 'Recently Active')
    ], required=False)
    sort_order = serializers.ChoiceField(choices=[
        ('asc', 'Ascending'),
        ('desc', 'Descending')
    ], required=False, default='desc')

