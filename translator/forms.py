from django import forms


class ExperienceInputForm(forms.Form):
    """Form collecting non-sensitive military experience for civilian skill translation."""

    experience_summary = forms.CharField(
        label='Experience Summary',
        min_length=20,
        widget=forms.Textarea(
            attrs={
                'rows': 4,
                'placeholder': (
                    'Example: Served 6 years as a supply chain and logistics specialist overseeing '
                    'inventory tracking, vendor coordination, and team scheduling across regional hubs.'
                ),
            }
        ),
        help_text='Summarize your role, scope, and core strengths using non-sensitive terms.',
    )
    responsibilities = forms.CharField(
        label='Key Responsibilities',
        min_length=20,
        widget=forms.Textarea(
            attrs={
                'rows': 4,
                'placeholder': (
                    'Example: Managed daily equipment readiness for a 25-person team, audited compliance '
                    'records, resolved shipping bottlenecks, and trained 8 junior staff members.'
                ),
            }
        ),
        help_text='List day-to-day duties, leadership scope, tools, processes, or measurable outcomes.',
    )
    identified_skills = forms.CharField(
        label='Skills Already Identified',
        required=False,
        widget=forms.Textarea(
            attrs={
                'rows': 3,
                'placeholder': (
                    'Example: Team leadership, inventory management, safety compliance, SOP documentation, '
                    'cross-functional communication'
                ),
            }
        ),
        help_text='Optional: list skills you already recognize—AI will expand and translate them.',
    )
    years_of_experience = forms.IntegerField(
        label='Years of Experience (Optional)',
        required=False,
        min_value=0,
        max_value=50,
        widget=forms.NumberInput(
            attrs={
                'placeholder': 'e.g., 6',
                'min': '0',
                'max': '50',
            }
        ),
    )
    preferred_industry = forms.CharField(
        label='Preferred Civilian Industry (Optional)',
        required=False,
        max_length=120,
        widget=forms.TextInput(
            attrs={
                'placeholder': 'e.g., Supply Chain & Logistics, Cybersecurity, Project Management',
                'list': 'industry-suggestions',
            }
        ),
    )
