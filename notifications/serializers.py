from rest_framework import serializers
from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    candidate_name = serializers.CharField(source='application.candidate_name', read_only=True)
    job_title = serializers.CharField(source='application.job.title', read_only=True)

    class Meta:
        model = Notification
        fields = ['id', 'application', 'candidate_name', 'job_title', 'message', 'is_read', 'created_at', 'user']
        read_only_fields = ['application', 'message', 'created_at', 'candidate_name', 'job_title']
