from django.db import models


class Application(models.Model):
    job = models.ForeignKey('jobs.Job', on_delete=models.CASCADE, related_name='applications')
    candidate_name = models.CharField(max_length=200)
    candidate_email = models.EmailField()
    skills = models.JSONField(default=list)
    score = models.FloatField(default=0.0)
    applied_at = models.DateTimeField(auto_now_add=True)
    resume = models.FileField(upload_to='resumes/', null=True, blank=True)
    ai_summary = models.TextField(blank=True, default='')

    class Meta:
        ordering = ['-score', '-applied_at']

    def __str__(self):
        return f"{self.candidate_name} → {self.job.title} ({self.score}%)"

    def calculate_score(self):
        required = {s.lower().strip() for s in self.job.required_skills}
        if not required:
            return 0.0
        candidate = {s.lower().strip() for s in self.skills}
        matched = len(required & candidate)
        return round((matched / len(required)) * 100, 2)
