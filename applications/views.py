from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework.response import Response
from .models import Application
from .serializers import ApplicationSerializer


class ApplicationViewSet(viewsets.ModelViewSet):
    queryset = Application.objects.all()
    serializer_class = ApplicationSerializer
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    @action(detail=True, methods=['post'])
    def generate_summary(self, request, pk=None):
        app = self.get_object()
        from ats_project.ai_utils import generate_candidate_summary
        summary = generate_candidate_summary(
            app.candidate_name,
            app.skills,
            app.job.title,
            app.job.required_skills,
            app.score,
        )
        app.ai_summary = summary
        app.save(update_fields=['ai_summary'])
        return Response({'summary': summary})

    @action(detail=True, methods=['post'])
    def parse_resume(self, request, pk=None):
        app = self.get_object()
        if not app.resume:
            return Response({'error': 'No resume uploaded for this application.'}, status=status.HTTP_400_BAD_REQUEST)
        from ats_project.ai_utils import extract_resume_text, extract_skills_from_resume
        text = extract_resume_text(app.resume.path)
        if not text:
            return Response({'error': 'Could not extract text from resume.'}, status=status.HTTP_422_UNPROCESSABLE_ENTITY)
        skills = extract_skills_from_resume(text, app.job.required_skills)
        if skills:
            app.skills = list({s for s in app.skills + skills})
            app.score = app.calculate_score()
            app.save(update_fields=['skills', 'score'])
        return Response({'extracted_skills': skills, 'updated_score': app.score})
