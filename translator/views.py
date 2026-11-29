from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ExperienceInputForm
from .models import SkillTranslation
from .services import GeminiTranslationError, translate_military_experience


INDUSTRY_SUGGESTIONS = [
    'Supply Chain & Logistics',
    'Project & Operations Management',
    'Cybersecurity & IT Operations',
    'Aviation & Aerospace Maintenance',
    'Healthcare Operations & Administration',
    'Manufacturing & Quality Assurance',
    'Emergency Management & Corporate Security',
    'Human Resources & Training',
]


def home(request):
    """Render the SecondMission AI landing page."""
    recent_count = SkillTranslation.objects.count()
    return render(request, 'home.html', {'recent_count': recent_count})


def translate_experience(request):
    """Display and process the non-sensitive veteran experience input form."""
    if request.method == 'POST':
        form = ExperienceInputForm(request.POST)
        if form.is_valid():
            cleaned = form.cleaned_data
            try:
                result_data, model_used = translate_military_experience(
                    experience_summary=cleaned['experience_summary'],
                    responsibilities=cleaned['responsibilities'],
                    identified_skills=cleaned.get('identified_skills', ''),
                    years_of_experience=cleaned.get('years_of_experience'),
                    preferred_industry=cleaned.get('preferred_industry', ''),
                )
            except GeminiTranslationError as exc:
                messages.error(request, str(exc))
            else:
                translation = SkillTranslation.objects.create(
                    experience_summary=cleaned['experience_summary'],
                    responsibilities=cleaned['responsibilities'],
                    identified_skills=cleaned.get('identified_skills', ''),
                    years_of_experience=cleaned.get('years_of_experience'),
                    preferred_industry=cleaned.get('preferred_industry', ''),
                    result_data=result_data,
                    model_used=model_used,
                )
                return redirect('translation_results', pk=translation.pk)
    else:
        form = ExperienceInputForm()

    return render(
        request,
        'translator/translate.html',
        {
            'form': form,
            'industry_suggestions': INDUSTRY_SUGGESTIONS,
        },
    )


def translation_results(request, pk):
    """Render the full AI skill translation, career matching, and skill gap dashboard."""
    translation = get_object_or_404(SkillTranslation, pk=pk)
    result = translation.result_data or {}

    translated_skills = result.get('translated_skills', [])
    career_matches = result.get('career_matches', [])
    skill_gap = result.get('skill_gap_analysis', {})

    return render(
        request,
        'translator/results.html',
        {
            'translation': translation,
            'result': result,
            'translated_skills': translated_skills,
            'career_matches': career_matches,
            'skill_gap': skill_gap,
        },
    )


def translation_history(request):
    """List saved translation reports for quick revisit during demos or transition planning."""
    translations = SkillTranslation.objects.all()[:20]
    return render(request, 'translator/history.html', {'translations': translations})
