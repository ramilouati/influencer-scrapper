from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator


class Creator(models.Model):
    """Model representing an influencer/creator on social media platforms."""
    
    PLATFORM_CHOICES = [
        ('instagram', 'Instagram'),
        ('tiktok', 'TikTok'),
        ('youtube', 'YouTube'),
    ]
    
    username = models.CharField(max_length=100, unique=True)
    display_name = models.CharField(max_length=200)
    platform = models.CharField(max_length=20, choices=PLATFORM_CHOICES)
    profile_url = models.URLField(blank=True, null=True)
    profile_picture = models.URLField(blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    
    # Follower metrics
    followers_count = models.PositiveIntegerField(default=0)
    following_count = models.PositiveIntegerField(default=0)
    
    # Content metrics
    posts_count = models.PositiveIntegerField(default=0, help_text="Number of posts/videos from scraping")
    
    # Account status
    is_verified = models.BooleanField(default=False)
    is_private = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    
    # Tracking info
    first_tracked = models.DateTimeField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now=True)
    
    # Competitor tracking
    is_competitor = models.BooleanField(default=False)
    competitor_notes = models.TextField(blank=True, null=True)
    
    class Meta:
        ordering = ['-followers_count', 'username']
        indexes = [
            models.Index(fields=['platform', 'followers_count']),
            models.Index(fields=['is_competitor', 'platform']),
        ]
    
    def __str__(self):
        return f"{self.display_name} (@{self.username}) - {self.platform}"
    
    @property
    def total_videos(self):
        return self.videos.count()
    
    @property
    def total_views(self):
        return sum(video.views for video in self.videos.all())
    
    @property
    def average_views(self):
        if self.total_videos > 0:
            return self.total_views / self.total_videos
        return 0
    
    @property
    def average_engagement_rate(self):
        videos = self.videos.all()
        if not videos:
            return 0
        
        total_engagement_rate = sum(
            (video.likes + video.comments + video.shares) / video.views * 100 
            for video in videos if video.views > 0
        )
        return total_engagement_rate / len(videos)
    
    @property
    def views_per_follower(self):
        if self.followers_count > 0:
            return self.total_views / self.followers_count
        return 0


class Video(models.Model):
    """Model representing a video/post from a creator."""
    
    CONTENT_TYPE_CHOICES = [
        ('reel', 'Reel'),
        ('post', 'Post'),
        ('story', 'Story'),
        ('video', 'Video'),
    ]
    
    creator = models.ForeignKey(Creator, on_delete=models.CASCADE, related_name='videos')
    platform_video_id = models.CharField(max_length=100, unique=True)
    caption = models.TextField(blank=True, null=True)
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPE_CHOICES, default='video')
    
    # Media URLs
    video_url = models.URLField(blank=True, null=True)
    thumbnail_url = models.URLField(blank=True, null=True)
    
    # Performance metrics
    views = models.PositiveIntegerField(default=0)
    likes = models.PositiveIntegerField(default=0)
    comments = models.PositiveIntegerField(default=0)
    shares = models.PositiveIntegerField(default=0)
    saves = models.PositiveIntegerField(default=0)
    
    # Engagement rate (calculated field)
    engagement_rate = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    
    # Video metadata
    duration = models.PositiveIntegerField(help_text="Duration in seconds", blank=True, null=True)
    aspect_ratio = models.CharField(max_length=20, blank=True, null=True)
    
    # Posting info
    posted_at = models.DateTimeField()
    first_tracked = models.DateTimeField(auto_now_add=True)
    last_updated = models.DateTimeField(auto_now=True)
    
    # Hashtags and mentions
    hashtags = models.JSONField(default=list, blank=True)
    mentions = models.JSONField(default=list, blank=True)
    
    # Performance tracking
    is_viral = models.BooleanField(default=False)
    viral_threshold = models.PositiveIntegerField(default=10000)
    
    class Meta:
        ordering = ['-posted_at']
        indexes = [
            models.Index(fields=['creator', 'posted_at']),
            models.Index(fields=['views', 'posted_at']),
            models.Index(fields=['engagement_rate', 'posted_at']),
        ]
    
    def __str__(self):
        return f"{self.creator.username} - {self.content_type} ({self.views:,} views)"
    
    def save(self, *args, **kwargs):
        # Calculate engagement rate
        if self.views > 0:
            engagement = self.likes + self.comments + self.shares
            self.engagement_rate = (engagement / self.views) * 100
        
        # Check if video is viral
        if self.views >= self.viral_threshold:
            self.is_viral = True
        
        super().save(*args, **kwargs)
    
    @property
    def views_per_follower(self):
        if self.creator.followers_count > 0:
            return self.views / self.creator.followers_count
        return 0
    
    @property
    def total_engagement(self):
        return self.likes + self.comments + self.shares


class PerformanceSnapshot(models.Model):
    """Model for tracking creator performance over time."""
    
    creator = models.ForeignKey(Creator, on_delete=models.CASCADE, related_name='performance_snapshots')
    snapshot_date = models.DateField()
    
    # Follower metrics
    followers_count = models.PositiveIntegerField()
    following_count = models.PositiveIntegerField()
    
    # Content metrics
    total_videos = models.PositiveIntegerField()
    total_views = models.PositiveIntegerField()
    average_views = models.DecimalField(max_digits=10, decimal_places=2)
    average_engagement_rate = models.DecimalField(max_digits=5, decimal_places=2)
    
    # Growth metrics
    followers_growth = models.IntegerField(help_text="Change in followers from previous snapshot")
    views_growth = models.IntegerField(help_text="Change in total views from previous snapshot")
    
    # Efficiency metrics
    views_per_follower = models.DecimalField(max_digits=10, decimal_places=4)
    videos_per_week = models.DecimalField(max_digits=5, decimal_places=2)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['creator', 'snapshot_date']
        ordering = ['-snapshot_date']
        indexes = [
            models.Index(fields=['creator', 'snapshot_date']),
            models.Index(fields=['snapshot_date', 'followers_growth']),
        ]
    
    def __str__(self):
        return f"{self.creator.username} - {self.snapshot_date}"


class CompetitorAnalysis(models.Model):
    """Model for tracking competitor performance and analysis."""
    
    creator = models.ForeignKey(Creator, on_delete=models.CASCADE, related_name='competitor_analyses')
    analyzed_at = models.DateTimeField(auto_now_add=True)
    
    # Performance comparison
    followers_rank = models.PositiveIntegerField(help_text="Rank among competitors")
    views_rank = models.PositiveIntegerField(help_text="Rank by total views")
    engagement_rank = models.PositiveIntegerField(help_text="Rank by engagement rate")
    
    # Growth analysis
    followers_growth_rate = models.DecimalField(max_digits=5, decimal_places=2, help_text="Monthly growth rate %")
    content_frequency = models.DecimalField(max_digits=5, decimal_places=2, help_text="Posts per week")
    
    # Content analysis
    top_performing_content_type = models.CharField(max_length=20, choices=Video.CONTENT_TYPE_CHOICES)
    best_posting_times = models.JSONField(default=list, help_text="Best posting times based on engagement")
    
    # Strategy insights
    strengths = models.JSONField(default=list, help_text="Identified strengths")
    weaknesses = models.JSONField(default=list, help_text="Identified weaknesses")
    opportunities = models.JSONField(default=list, help_text="Identified opportunities")
    threats = models.JSONField(default=list, help_text="Identified threats")
    
    notes = models.TextField(blank=True, null=True)
    
    class Meta:
        ordering = ['-analyzed_at']
        indexes = [
            models.Index(fields=['creator', 'analyzed_at']),
            models.Index(fields=['followers_rank', 'analyzed_at']),
        ]
    
    def __str__(self):
        return f"Competitor Analysis - {self.creator.username} ({self.analyzed_at.strftime('%Y-%m-%d')})"
