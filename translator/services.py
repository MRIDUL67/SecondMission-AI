"""Gemini AI integration for translating military experience into civilian careers."""

from __future__ import annotations

import logging
from typing import Any

from django.conf import settings
from google import genai
from google.genai import errors as genai_errors
from google.genai import types
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)

FALLBACK_MODELS = (
    'gemini-3.5-flash-lite',
    'gemini-3.5-flash',
    'gemini-2.5-flash',
)


class GeminiTranslationError(Exception):
    """Raised when Gemini translation fails or returns invalid data."""


class TranslatedSkill(BaseModel):
    skill_name: str = Field(description='Clear civilian competency or skill name.')
    explanation: str = Field(
        description='Plain-language explanation of what this competency represents based on the input.'
    )
    civilian_relevance: str = Field(
        description='Why civilian employers value this skill and where it applies.'
    )
    professional_example: str = Field(
        description='A concrete resume or interview statement grounded strictly in the stated experience.'
    )


class CareerMatch(BaseModel):
    career_title: str = Field(description='Relevant civilian career or job title.')
    match_score: int = Field(
        ge=1,
        le=100,
        description='Estimated alignment percentage from 1 to 100 based on provided experience.',
    )
    why_it_matches: str = Field(
        description='Explanation connecting the veteran’s stated background to this career.'
    )
    relevant_transferable_skills: list[str] = Field(
        description='Transferable civilian skills from the input that directly support this role.'
    )
    potential_industries: list[str] = Field(
        description='Civilian industries hiring for this role.'
    )
    skills_to_improve: list[str] = Field(
        description='Civilian tools, terminology, or competencies to strengthen for this role.'
    )


class SkillGapAnalysis(BaseModel):
    existing_transferable_skills: list[str] = Field(
        description='Strong civilian-ready skills already evidenced in the veteran’s experience.'
    )
    potential_missing_skills: list[str] = Field(
        description='Civilian skills, tools, or credentials not yet evidenced that employers commonly seek.'
    )
    suggested_learning_topics: list[str] = Field(
        description='Practical courses, certifications, or learning topics to bridge the gaps.'
    )
    recommended_next_steps: list[str] = Field(
        description='Concrete, sequential next steps for career transition.'
    )


class TranslationResult(BaseModel):
    profile_headline: str = Field(
        description='Concise civilian-ready professional headline summarizing the veteran’s strengths.'
    )
    executive_summary: str = Field(
        description='2-3 sentence civilian career summary strictly reflecting the submitted experience.'
    )
    translated_skills: list[TranslatedSkill] = Field(
        description='4 to 8 civilian competencies translated from the veteran’s experience.'
    )
    career_matches: list[CareerMatch] = Field(
        description='At least 3 realistic civilian career recommendations ranked by fit.'
    )
    skill_gap_analysis: SkillGapAnalysis = Field(
        description='Structured analysis of strengths, skill gaps, learning topics, and next steps.'
    )


SYSTEM_INSTRUCTION = """You are SecondMission AI, an expert military-to-civilian career transition advisor and talent strategist.

Your mission is to translate a military veteran's non-sensitive experience into clear, accurate civilian competencies, realistic career recommendations, and an actionable skill gap analysis.

Strict rules:
1. NEVER invent qualifications, degrees, security clearances, ranks, years of experience, or achievements not present in the user's input.
2. Translate military-sounding phrasing into clear civilian corporate and industry terminology.
3. For every translated skill, provide a grounded professional example suitable for a resume or LinkedIn profile.
4. Recommend at least 3 distinct, realistic civilian career paths. If a preferred civilian industry is provided, prioritize relevant roles within or adjacent to that industry while keeping recommendations grounded in actual experience.
5. Keep tone respectful, empowering, practical, and executive-ready."""


def _build_user_prompt(
    *,
    experience_summary: str,
    responsibilities: str,
    identified_skills: str,
    years_of_experience: int | None,
    preferred_industry: str,
) -> str:
    years_text = f'{years_of_experience} years' if years_of_experience is not None else 'Not specified'
    industry_text = preferred_industry.strip() if preferred_industry.strip() else 'Open to best-fit industries'
    skills_text = identified_skills.strip() if identified_skills.strip() else 'None specified by user'

    return (
        'Analyze the following non-sensitive veteran background and produce a structured civilian '
        'skill translation, at least 3 career matches, and a skill gap analysis.\n\n'
        f'Experience Summary:\n{experience_summary.strip()}\n\n'
        f'Key Responsibilities:\n{responsibilities.strip()}\n\n'
        f'Skills Already Identified by User:\n{skills_text}\n\n'
        f'Years of Experience: {years_text}\n'
        f'Preferred Civilian Industry: {industry_text}\n'
    )


def translate_military_experience(
    *,
    experience_summary: str,
    responsibilities: str,
    identified_skills: str = '',
    years_of_experience: int | None = None,
    preferred_industry: str = '',
) -> tuple[dict[str, Any], str]:
    """Call Google Gemini to translate veteran experience into structured civilian career insights."""
    api_key = (settings.GEMINI_API_KEY or '').strip()
    configured_model = (settings.GEMINI_MODEL or 'gemini-3.5-flash-lite').strip()

    if not api_key:
        raise GeminiTranslationError(
            'Gemini API key is missing. Add GEMINI_API_KEY to your .env configuration.'
        )

    prompt = _build_user_prompt(
        experience_summary=experience_summary,
        responsibilities=responsibilities,
        identified_skills=identified_skills,
        years_of_experience=years_of_experience,
        preferred_industry=preferred_industry,
    )

    candidate_models = [configured_model] + [
        m for m in FALLBACK_MODELS if m != configured_model
    ]

    response = None
    model_used = configured_model
    client = genai.Client(api_key=api_key)
    try:
        config = types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            temperature=0.3,
            response_mime_type='application/json',
            response_schema=TranslationResult,
        )
        for index, candidate in enumerate(candidate_models):
            try:
                response = client.models.generate_content(
                    model=candidate,
                    contents=prompt,
                    config=config,
                )
                model_used = candidate
                break
            except genai_errors.ClientError as exc:
                is_not_found = getattr(exc, 'code', None) == 404 or '404' in str(exc)
                has_fallback = index < len(candidate_models) - 1
                if is_not_found and has_fallback:
                    logger.warning('Configured Gemini model %s unavailable (404); trying fallback.', candidate)
                    continue
                logger.exception('Gemini API client error')
                raise GeminiTranslationError(
                    'Unable to complete AI skill translation right now. Please verify your Gemini configuration and try again.'
                ) from exc
            except Exception as exc:
                logger.exception('Gemini API call failed')
                raise GeminiTranslationError(
                    'Unable to complete AI skill translation right now. Please verify your Gemini configuration and try again.'
                ) from exc
    finally:
        client.close()

    raw_text = getattr(response, 'text', None)
    if not raw_text:
        raise GeminiTranslationError('Gemini returned an empty response. Please try again.')

    try:
        parsed = TranslationResult.model_validate_json(raw_text)
    except Exception as exc:
        logger.exception('Failed to parse Gemini structured response')
        raise GeminiTranslationError(
            'AI response could not be structured properly. Please try submitting again.'
        ) from exc

    if len(parsed.career_matches) < 3 or not parsed.translated_skills:
        raise GeminiTranslationError(
            'Incomplete career translation generated. Please try submitting again.'
        )

    return parsed.model_dump(), model_used
