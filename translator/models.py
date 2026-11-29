import uuid
from django.db import models


class SkillTranslation(models.Model):
    """Stores a veteran's non-sensitive input and the Gemini-generated career report."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    experience_summary = models.TextField()
    responsibilities = models.TextField()
    identified_skills = models.TextField(blank=True)
    years_of_experience = models.PositiveIntegerField(null=True, blank=True)
    preferred_industry = models.CharField(max_length=120, blank=True)
    result_data = models.JSONField(default=dict)
    model_used = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self) -> str:
        headline = self.result_data.get('profile_headline') or self.experience_summary[:50]
        return f'{headline} ({self.created_at:%Y-%m-%d})'
