from rest_framework import serializers
from .models import Application


class ApplicationSerializer(serializers.ModelSerializer):
    job_title = serializers.CharField(source='job.title', read_only=True)
    required_skills = serializers.ListField(source='job.required_skills', read_only=True)
    resume_url = serializers.SerializerMethodField()

    class Meta:
        model = Application
        fields = [
            'id', 'job', 'job_title', 'required_skills',
            'candidate_name', 'candidate_email', 'skills',
            'score', 'ai_summary', 'applied_at', 'resume', 'resume_url',
        ]
        read_only_fields = ['score', 'ai_summary', 'applied_at', 'job']

    def get_resume_url(self, obj):
        if obj.resume:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.resume.url)
        return None

    def validate(self, attrs):
        # Duplicate detection
        job = self.context.get('job') or attrs.get('job')
        email = attrs.get('candidate_email', '')
        if job and Application.objects.filter(job=job, candidate_email__iexact=email).exists():
            raise serializers.ValidationError(
                {'candidate_email': f'An application from {email} already exists for this job.'}
            )
        return attrs

    def create(self, validated_data):
        application = Application(**validated_data)
        application.score = application.calculate_score()

        # Auto-extract skills from resume if uploaded and skills list is empty
        if application.resume and not application.skills:
            try:
                from ats_project.ai_utils import extract_resume_text, extract_skills_from_resume
                text = extract_resume_text(application.resume.path)
                if text:
                    extracted = extract_skills_from_resume(text, application.job.required_skills)
                    if extracted:
                        application.skills = extracted
                        application.score = application.calculate_score()
            except Exception:
                pass

        application.save()

        from notifications.models import Notification
        Notification.objects.create(
            application=application,
            message=(
                f'New application from {application.candidate_name} '
                f'for "{application.job.title}" - Score: {application.score}%'
            ),
        )
        return application
