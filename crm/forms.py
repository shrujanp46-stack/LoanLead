from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied

from .models import (
    Lead,
    Industry,
    Branch,
    LeadStage,
    UserProfile,
    FollowUp,
    DocumentChecklist,
)


# ==========================================
# LEAD FORM
# ==========================================

class LeadForm(forms.ModelForm):

    class Meta:
        model = Lead

        fields = [
            'full_name',
            'email',
            'phone',
            'industry',
            'branch',
            'stage',
            'assigned_to',
            'source',
            'notes',
        ]

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['industry'].queryset = (
            Industry.objects.filter(is_active=True)
        )

        self.fields['branch'].queryset = (
            Branch.objects.filter(is_active=True)
        )

        self.fields['stage'].queryset = (
            LeadStage.objects.filter(
                is_active=True,
                industry__is_active=True
            )
        )

        self.fields['assigned_to'].queryset = (
            User.objects.filter(
                is_active=True,
                userprofile__role=UserProfile.Role.AGENT
            )
        )

        profile = getattr(user, 'userprofile', None)

        if not user.is_superuser:

            if not profile:
                raise PermissionDenied('CRM profile required.')

            if profile.role not in [
                UserProfile.Role.ADMIN,
                UserProfile.Role.MANAGER,
                UserProfile.Role.AGENT,
            ]:
                raise PermissionDenied('Invalid CRM role.')

            if profile.role in [
                UserProfile.Role.MANAGER,
                UserProfile.Role.AGENT
            ]:

                if not profile.branch_id:
                    raise PermissionDenied(
                        'Branch assignment required.'
                    )

                self.fields['branch'].queryset = (
                    self.fields['branch'].queryset.filter(
                        pk=profile.branch_id
                    )
                )

                self.initial['branch'] = profile.branch_id
                self.fields['branch'].disabled = True

                self.fields['assigned_to'].queryset = (
                    self.fields['assigned_to'].queryset.filter(
                        userprofile__branch_id=profile.branch_id
                    )
                )

            if profile.role == UserProfile.Role.AGENT:

                self.fields['assigned_to'].queryset = (
                    self.fields['assigned_to'].queryset.filter(
                        pk=user.pk
                    )
                )

                self.initial['assigned_to'] = user.pk
                self.fields['assigned_to'].disabled = True
                self.fields['assigned_to'].required = True

        for field in self.fields.values():

            if isinstance(field.widget, forms.Select):
                field.widget.attrs['class'] = 'form-select'
            else:
                field.widget.attrs['class'] = 'form-control'

        self.fields['notes'].widget.attrs['rows'] = 4

    def clean(self):

        cleaned_data = super().clean()

        industry = cleaned_data.get('industry')
        stage = cleaned_data.get('stage')
        branch = cleaned_data.get('branch')
        agent = cleaned_data.get('assigned_to')

        if industry and stage:
            if stage.industry_id != industry.id:
                self.add_error(
                    'stage',
                    'Selected stage must belong to the selected industry.'
                )

        if branch and agent:
            if agent.userprofile.branch_id != branch.id:
                self.add_error(
                    'assigned_to',
                    'Agent must belong to the selected branch.'
                )

        return cleaned_data


# ==========================================
# FOLLOW-UP FORM
# ==========================================

class FollowUpForm(forms.ModelForm):

    class Meta:
        model = FollowUp

        fields = [
            'scheduled_at',
            'notes',
            'status',
        ]

        widgets = {
            'scheduled_at': forms.DateTimeInput(
                format='%Y-%m-%dT%H:%M',
                attrs={
                    'type': 'datetime-local',
                    'class': 'form-control',
                }
            ),

            'notes': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4,
                }
            ),

            'status': forms.Select(
                attrs={
                    'class': 'form-select',
                }
            ),
        }


# ==========================================
# DOCUMENT CHECKLIST FORM
# ==========================================

class DocumentForm(forms.ModelForm):

    class Meta:
        model = DocumentChecklist

        fields = [
            'document_name',
            'is_required',
            'status',
            'remarks',
        ]

        widgets = {
            'document_name': forms.TextInput(
                attrs={
                    'class': 'form-control',
                }
            ),

            'is_required': forms.CheckboxInput(
                attrs={
                    'class': 'form-check-input',
                }
            ),

            'status': forms.Select(
                attrs={
                    'class': 'form-select',
                }
            ),

            'remarks': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4,
                }
            ),
        }