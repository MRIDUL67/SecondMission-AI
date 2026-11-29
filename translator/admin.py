from django.contrib import admin
from .models import SkillTranslation


@admin.register(SkillTranslation)
class SkillTranslationAdmin(admin.ModelAdmin):
    list_display = ('id', 'preferred_industry', 'years_of_experience', 'model_used', 'created_at')
    list_filter = ('preferred_industry', 'model_used', 'created_at')
    search_fields = ('experience_summary', 'responsibilities', 'identified_skills')
    readonly_fields = ('id', 'created_at')
