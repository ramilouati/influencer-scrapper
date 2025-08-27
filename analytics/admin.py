from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.db.models import Avg, Sum, Count
from .models import Creator, Video, PerformanceSnapshot, CompetitorAnalysis


@admin.register(Creator)
class CreatorAdmin(admin.ModelAdmin):
    list_display = [
        'username', 'display_name', 'platform', 'followers_count', 
        'total_videos', 'total_views', 'average_views', 'average_engagement_rate',
        'is_competitor', 'is_active'
    ]
    list_filter = [
        'platform', 'is_competitor', 'is_active', 'is_verified', 
        'first_tracked', 'last_updated'
    ]
    search_fields = ['username', 'display_name', 'bio']
    readonly_fields = [
        'total_videos', 'total_views', 'average_views', 
        'average_engagement_rate', 'views_per_follower'
    ]
    fieldsets = (
        ('Basic Information', {
            'fields': ('username', 'display_name', 'platform', 'bio')
        }),
        ('Profile Details', {
            'fields': ('profile_url', 'profile_picture', 'is_verified', 'is_private')
        }),
        ('Metrics', {
            'fields': ('followers_count', 'following_count')
        }),
        ('Status', {
            'fields': ('is_active', 'is_competitor', 'competitor_notes')
        }),
        ('Tracking', {
            'fields': ('first_tracked', 'last_updated')
        }),
        ('Calculated Metrics', {
            'fields': ('total_videos', 'total_views', 'average_views', 
                      'average_engagement_rate', 'views_per_follower'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            total_videos_count=Count('videos'),
            total_views_sum=Sum('videos__views'),
            avg_views=Avg('videos__views'),
            avg_engagement=Avg('videos__engagement_rate')
        )


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = [
        'creator_link', 'content_type', 'views', 'likes', 'comments', 
        'shares', 'engagement_rate', 'posted_at', 'is_viral'
    ]
    list_filter = [
        'creator__platform', 'content_type', 'is_viral', 'posted_at',
        'creator__is_competitor'
    ]
    search_fields = ['creator__username', 'caption', 'platform_video_id']
    readonly_fields = ['engagement_rate', 'is_viral', 'first_tracked', 'last_updated']
    date_hierarchy = 'posted_at'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('creator', 'platform_video_id', 'caption', 'content_type')
        }),
        ('Media', {
            'fields': ('video_url', 'thumbnail_url', 'duration', 'aspect_ratio')
        }),
        ('Performance Metrics', {
            'fields': ('views', 'likes', 'comments', 'shares', 'saves')
        }),
        ('Calculated Fields', {
            'fields': ('engagement_rate', 'is_viral', 'viral_threshold'),
            'classes': ('collapse',)
        }),
        ('Metadata', {
            'fields': ('posted_at', 'hashtags', 'mentions'),
            'classes': ('collapse',)
        }),
        ('Tracking', {
            'fields': ('first_tracked', 'last_updated'),
            'classes': ('collapse',)
        }),
    )
    
    def creator_link(self, obj):
        if obj.creator:
            url = reverse('admin:analytics_creator_change', args=[obj.creator.id])
            return format_html('<a href="{}">{}</a>', url, obj.creator.username)
        return '-'
    creator_link.short_description = 'Creator'
    creator_link.admin_order_field = 'creator__username'


@admin.register(PerformanceSnapshot)
class PerformanceSnapshotAdmin(admin.ModelAdmin):
    list_display = [
        'creator', 'snapshot_date', 'followers_count', 'total_videos',
        'total_views', 'average_views', 'average_engagement_rate',
        'followers_growth', 'views_growth'
    ]
    list_filter = ['creator__platform', 'snapshot_date', 'creator__is_competitor']
    search_fields = ['creator__username']
    date_hierarchy = 'snapshot_date'
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Creator & Date', {
            'fields': ('creator', 'snapshot_date')
        }),
        ('Follower Metrics', {
            'fields': ('followers_count', 'following_count', 'followers_growth')
        }),
        ('Content Metrics', {
            'fields': ('total_videos', 'total_views', 'average_views', 'views_growth')
        }),
        ('Engagement & Efficiency', {
            'fields': ('average_engagement_rate', 'views_per_follower', 'videos_per_week')
        }),
        ('Tracking', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )


@admin.register(CompetitorAnalysis)
class CompetitorAnalysisAdmin(admin.ModelAdmin):
    list_display = [
        'creator', 'analyzed_at', 'followers_rank', 'views_rank', 
        'engagement_rank', 'followers_growth_rate', 'content_frequency'
    ]
    list_filter = ['creator__platform', 'analyzed_at', 'creator__is_competitor']
    search_fields = ['creator__username', 'notes']
    readonly_fields = ['analyzed_at']
    
    fieldsets = (
        ('Creator & Analysis', {
            'fields': ('creator', 'analyzed_at')
        }),
        ('Performance Rankings', {
            'fields': ('followers_rank', 'views_rank', 'engagement_rank')
        }),
        ('Growth Analysis', {
            'fields': ('followers_growth_rate', 'content_frequency')
        }),
        ('Content Analysis', {
            'fields': ('top_performing_content_type', 'best_posting_times'),
            'classes': ('collapse',)
        }),
        ('SWOT Analysis', {
            'fields': ('strengths', 'weaknesses', 'opportunities', 'threats'),
            'classes': ('collapse',)
        }),
        ('Notes', {
            'fields': ('notes',),
            'classes': ('collapse',)
        }),
    )


# Custom admin site configuration
admin.site.site_header = "Influencer Analytics Admin"
admin.site.site_title = "Influencer Analytics"
admin.site.index_title = "Welcome to Influencer Analytics Platform"
