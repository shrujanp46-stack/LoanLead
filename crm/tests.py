from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from .models import (
    Industry,
    Branch,
    LeadStage,
    Lead,
    UserProfile,
    ActivityLog,
)

from .forms import LeadForm
from .views import get_visible_leads


class CRMTests(TestCase):

    def setUp(self):

        self.admin = User.objects.create_superuser(
            username='testadmin',
            password='TestPassword123!'
        )

        self.branch = Branch.objects.create(
            name='Bengaluru',
            location='Karnataka'
        )

        self.other_branch = Branch.objects.create(
            name='Mysuru',
            location='Karnataka'
        )

        self.industry = Industry.objects.create(
            name='Finance'
        )

        self.education = Industry.objects.create(
            name='Education'
        )

        self.stage = LeadStage.objects.create(
            industry=self.industry,
            name='New',
            order=1
        )

        self.education_stage = LeadStage.objects.create(
            industry=self.education,
            name='Enquiry',
            order=1
        )

        self.manager = User.objects.create_user(
            username='testmanager',
            password='TestPassword123!'
        )

        UserProfile.objects.create(
            user=self.manager,
            role=UserProfile.Role.MANAGER,
            branch=self.branch
        )

        self.agent = User.objects.create_user(
            username='testagent',
            password='TestPassword123!'
        )

        UserProfile.objects.create(
            user=self.agent,
            role=UserProfile.Role.AGENT,
            branch=self.branch
        )

        self.lead = Lead.objects.create(
            full_name='Demo Customer',
            phone='9999999999',
            industry=self.industry,
            branch=self.branch,
            stage=self.stage,
            assigned_to=self.agent,
            created_by=self.admin
        )

        self.other_lead = Lead.objects.create(
            full_name='Other Customer',
            phone='8888888888',
            industry=self.industry,
            branch=self.other_branch,
            stage=self.stage,
            created_by=self.admin
        )

    def test_login(self):

        response = self.client.post(
            reverse('crm:login'),
            {
                'username': 'testadmin',
                'password': 'TestPassword123!'
            }
        )

        self.assertRedirects(
            response,
            reverse('crm:dashboard')
        )

    def test_dashboard_requires_login(self):

        response = self.client.get(
            reverse('crm:dashboard')
        )

        self.assertEqual(response.status_code, 302)

    def test_admin_visibility(self):

        leads = get_visible_leads(self.admin)

        self.assertEqual(leads.count(), 2)

    def test_manager_visibility(self):

        leads = get_visible_leads(self.manager)

        self.assertEqual(leads.count(), 1)
        self.assertIn(self.lead, leads)
        self.assertNotIn(self.other_lead, leads)

    def test_agent_visibility(self):

        leads = get_visible_leads(self.agent)

        self.assertEqual(leads.count(), 1)
        self.assertIn(self.lead, leads)

    def test_unauthorized_lead_access(self):

        self.client.force_login(self.agent)

        response = self.client.get(
            reverse(
                'crm:lead_detail',
                args=[self.other_lead.pk]
            )
        )

        self.assertEqual(response.status_code, 404)

    def test_create_lead(self):

        self.client.force_login(self.admin)

        response = self.client.post(
            reverse('crm:lead_create'),
            {
                'full_name': 'New Customer',
                'phone': '7777777777',
                'industry': self.industry.pk,
                'branch': self.branch.pk,
                'stage': self.stage.pk,
                'assigned_to': self.agent.pk,
                'source': 'Website',
                'notes': 'Test lead'
            }
        )

        self.assertEqual(response.status_code, 302)

        self.assertTrue(
            Lead.objects.filter(
                full_name='New Customer'
            ).exists()
        )

    def test_invalid_industry_stage(self):

        form = LeadForm(
            data={
                'full_name': 'Invalid Lead',
                'phone': '9999999999',
                'industry': self.industry.pk,
                'branch': self.branch.pk,
                'stage': self.education_stage.pk,
                'assigned_to': self.agent.pk
            },
            user=self.admin
        )

        self.assertFalse(form.is_valid())
        self.assertIn('stage', form.errors)

    def test_audit_log(self):

        ActivityLog.objects.create(
            lead=self.lead,
            performed_by=self.admin,
            action='LEAD_CREATED',
            description='Test activity'
        )

        self.assertTrue(
            self.lead.activities.filter(
                action='LEAD_CREATED'
            ).exists()
        )