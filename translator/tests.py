from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from .models import SkillTranslation
from .services import GeminiTranslationError


SAMPLE_RESULT = {
    'profile_headline': 'Operations & Supply Chain Leader',
    'executive_summary': 'Experienced team leader specializing in logistics and compliance.',
    'translated_skills': [
        {
            'skill_name': 'Supply Chain Operations',
            'explanation': 'Coordinated end-to-end inventory tracking and distribution.',
            'civilian_relevance': 'Critical for warehouse, retail, and manufacturing operations.',
            'professional_example': 'Directed inventory controls across 3,000+ SKUs with 99% accuracy.',
        }
    ],
    'career_matches': [
        {
            'career_title': 'Operations Manager',
            'match_score': 91,
            'why_it_matches': 'Direct alignment with team supervision and process readiness.',
            'relevant_transferable_skills': ['Team Leadership', 'Process Optimization'],
            'potential_industries': ['Logistics', 'Manufacturing'],
            'skills_to_improve': ['ERP software familiarity'],
        },
        {
            'career_title': 'Supply Chain Analyst',
            'match_score': 86,
            'why_it_matches': 'Strong background in inventory auditing and vendor schedules.',
            'relevant_transferable_skills': ['Inventory Control', 'Compliance'],
            'potential_industries': ['E-Commerce', 'Distribution'],
            'skills_to_improve': ['SQL & Tableau'],
        },
        {
            'career_title': 'Project Coordinator',
            'match_score': 82,
            'why_it_matches': 'Experience coordinating cross-functional teams and SOPs.',
            'relevant_transferable_skills': ['SOP Documentation', 'Scheduling'],
            'potential_industries': ['Technology', 'Healthcare Operations'],
            'skills_to_improve': ['Agile/Scrum terminology'],
        },
    ],
    'skill_gap_analysis': {
        'existing_transferable_skills': ['Team Leadership', 'Inventory Control'],
        'potential_missing_skills': ['Enterprise ERP Tools', 'Data Visualization'],
        'suggested_learning_topics': ['Lean Six Sigma Yellow Belt', 'Excel & Power BI'],
        'recommended_next_steps': [
            'Translate military duties into quantified resume bullets.',
            'Earn an entry-level supply chain or project management certificate.',
        ],
    },
}


class TranslatorFlowTests(TestCase):
    def test_landing_page_renders_required_content(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'SecondMission AI')
        self.assertContains(response, 'Your Experience. Your Next Mission.')
        self.assertContains(response, 'Start Your Journey')
        self.assertContains(response, 'aria-controls="nav-links"')
        self.assertContains(response, 'Skip to main content')

    def test_experience_input_page_renders_opsec_warning_and_fields(self):
        response = self.client.get(reverse('translate_experience'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            'Never enter classified, sensitive or operational military information.',
        )
        self.assertContains(response, 'name="experience_summary"')
        self.assertContains(response, 'name="responsibilities"')
        self.assertContains(response, 'name="identified_skills"')
        self.assertContains(response, 'name="years_of_experience"')
        self.assertContains(response, 'name="preferred_industry"')

    @patch('translator.views.translate_military_experience')
    def test_valid_submission_saves_record_and_renders_dashboard(self, mock_translate):
        mock_translate.return_value = (SAMPLE_RESULT, 'gemini-2.5-flash')

        response = self.client.post(
            reverse('translate_experience'),
            data={
                'experience_summary': 'Served 6 years leading supply chain and inventory teams.',
                'responsibilities': 'Supervised 14 staff, maintained 99% inventory accuracy, ran audits.',
                'identified_skills': 'Leadership, Inventory Management',
                'years_of_experience': 6,
                'preferred_industry': 'Supply Chain & Logistics',
            },
        )

        self.assertEqual(SkillTranslation.objects.count(), 1)
        record = SkillTranslation.objects.first()
        self.assertRedirects(response, reverse('translation_results', kwargs={'pk': record.pk}))

        dashboard = self.client.get(reverse('translation_results', kwargs={'pk': record.pk}))
        self.assertEqual(dashboard.status_code, 200)
        self.assertContains(dashboard, 'Supply Chain Operations')
        self.assertContains(dashboard, 'Operations Manager')
        self.assertContains(dashboard, 'Supply Chain Analyst')
        self.assertContains(dashboard, 'Project Coordinator')
        self.assertContains(dashboard, 'Skill Gap Analysis')
        self.assertContains(dashboard, 'Print / Export Career Report')

    @patch('translator.views.translate_military_experience')
    def test_gemini_error_shows_message_without_creating_record(self, mock_translate):
        mock_translate.side_effect = GeminiTranslationError('Temporary AI error.')

        response = self.client.post(
            reverse('translate_experience'),
            data={
                'experience_summary': 'Served 6 years leading supply chain and inventory teams.',
                'responsibilities': 'Supervised 14 staff, maintained 99% inventory accuracy, ran audits.',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Temporary AI error.')
        self.assertEqual(SkillTranslation.objects.count(), 0)

    def test_history_page_renders(self):
        SkillTranslation.objects.create(
            experience_summary='Logistics experience summary for testing history view.',
            responsibilities='Managed daily operations and team readiness.',
            result_data=SAMPLE_RESULT,
            model_used='gemini-2.5-flash',
        )
        response = self.client.get(reverse('translation_history'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Operations &amp; Supply Chain Leader')

    def test_empty_history_page_renders_clean_state(self):
        response = self.client.get(reverse('translation_history'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'No Saved Career Reports Yet')
