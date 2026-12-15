from django.contrib.auth.models import User

from .models import (
    Industry,
    Branch,
    Lead,
    FollowUp,
    DocumentChecklist,
)


def dashboard_callback(request, context):

    context.update({
        'total_leads': Lead.objects.count(),

        'total_users': User.objects.count(),

        'active_industries': Industry.objects.filter(
            is_active=True
        ).count(),

        'active_branches': Branch.objects.filter(
            is_active=True
        ).count(),

        'pending_followups': FollowUp.objects.filter(
            status='PENDING'
        ).count(),

        'verified_documents': DocumentChecklist.objects.filter(
            status='VERIFIED'
        ).count(),

        'recent_leads': Lead.objects.select_related(
            'industry',
            'branch',
            'stage',
            'assigned_to'
        ).order_by('-created_at')[:5],
    })

    return context