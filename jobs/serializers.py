from rest_framework import serializers
from .models import Job


class JobSerializer(serializers.ModelSerializer):
    application_count = serializers.SerializerMethodField()
    top_score = serializers.SerializerMethodField()

    class Meta:
        model = Job
        fields = ['id', 'title', 'required_skills', 'status', 'created_at', 'application_count', 'top_score']

    def get_application_count(self, obj):
        return obj.applications.count()

    def get_top_score(self, obj):
        top = obj.applications.order_by('-score').first()
        return top.score if top else None
