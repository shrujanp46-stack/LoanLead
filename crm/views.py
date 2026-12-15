from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Q
from django.utils import timezone

from .forms import LeadForm

from .models import (
    Lead,
    Industry,
    Branch,
    LeadStage,
    FollowUp,
    DocumentChecklist,
    UserProfile,
    ActivityLog,
)


# Role-based lead visibility
def get_visible_leads(user):

    profile = getattr(user, 'userprofile', None)

    if user.is_superuser:
        return Lead.objects.all()

    if not profile:
        return Lead.objects.none()

    if profile.role == UserProfile.Role.ADMIN:
        return Lead.objects.all()

    if profile.role == UserProfile.Role.MANAGER:
        if not profile.branch_id:
            return Lead.objects.none()

        return Lead.objects.filter(branch=profile.branch)

    if profile.role == UserProfile.Role.AGENT:
        return Lead.objects.filter(assigned_to=user)

    return Lead.objects.none()


@login_required
def dashboard(request):

    user = request.user
    profile = getattr(user, 'userprofile', None)

    # Identify role and branch
    if user.is_superuser:
        role = 'Admin'
        branch = 'All Branches'

    elif profile:
        role = profile.get_role_display()

        if profile.role == UserProfile.Role.ADMIN:
            branch = 'All Branches'
        else:
            branch = (
                profile.branch.name
                if profile.branch else 'Not Assigned'
            )

    else:
        raise PermissionDenied('No CRM profile assigned.')

    # Role-based leads
    leads = get_visible_leads(user)

    # Conversion stages
    converted_stages = [
        'Approved',
        'Enrolled',
        'Follow-up Done',
    ]

    unsuccessful_stages = [
        'Rejected',
        'Dropped',
        'Not Interested',
    ]

    # Dashboard statistics
    total_leads = leads.count()

    converted_leads = leads.filter(
        stage__name__in=converted_stages
    ).count()

    active_leads = leads.exclude(
        stage__name__in=converted_stages + unsuccessful_stages
    ).count()

    conversion_rate = round(
        (converted_leads / total_leads) * 100, 1
    ) if total_leads else 0

    # Follow-ups
    followups = FollowUp.objects.filter(
        lead__in=leads
    )

    if role == 'Agent':
        followups = followups.filter(assigned_to=user)

    pending_followups = followups.filter(
        status=FollowUp.Status.PENDING
    )

    now = timezone.now()

    overdue_followups = pending_followups.filter(
        scheduled_at__lt=now
    ).count()

    upcoming_followups = pending_followups.filter(
        scheduled_at__gte=now
    ).select_related(
        'lead', 'assigned_to'
    ).order_by('scheduled_at')[:5]

    # Document statistics
    verified_documents = DocumentChecklist.objects.filter(
        lead__in=leads,
        status=DocumentChecklist.Status.VERIFIED
    ).count()

    # Industry overview
    industries = Industry.objects.filter(
        is_active=True
    ).annotate(
        lead_count=Count(
            'leads',
            filter=Q(leads__in=leads)
        ),
        converted_count=Count(
            'leads',
            filter=Q(
                leads__in=leads,
                leads__stage__name__in=converted_stages
            )
        )
    ).order_by('name')

    for industry in industries:
        industry.conversion_rate = round(
            (industry.converted_count / industry.lead_count) * 100,
            1
        ) if industry.lead_count else 0

    # Recent leads
    recent_leads = leads.select_related(
        'industry',
        'branch',
        'stage',
        'assigned_to'
    ).order_by('-updated_at')[:5]

    # Send data to dashboard template
    context = {
        'role': role,
        'branch': branch,
        'total_leads': total_leads,
        'active_leads': active_leads,
        'converted_leads': converted_leads,
        'conversion_rate': conversion_rate,
        'pending_followups': pending_followups.count(),
        'overdue_followups': overdue_followups,
        'upcoming_followups': upcoming_followups,
        'verified_documents': verified_documents,
        'active_industries': industries.count(),
        'industries': industries,
        'recent_leads': recent_leads,
        'current_date': timezone.localdate(),
    }

    return render(request, 'crm/dashboard.html', context)

@login_required
def lead_management(request):

    user = request.user
    profile = getattr(user, 'userprofile', None)

    # Role and branch
    if user.is_superuser:
        role = 'Admin'
        branch = 'All Branches'

    elif profile:
        role = profile.get_role_display()

        if profile.role == UserProfile.Role.ADMIN:
            branch = 'All Branches'
        else:
            branch = (
                profile.branch.name
                if profile.branch else 'Not Assigned'
            )

    else:
        raise PermissionDenied('No CRM profile assigned.')

    # Role-based lead visibility
    visible_leads = get_visible_leads(user)

    leads = visible_leads.select_related(
        'industry',
        'branch',
        'stage',
        'assigned_to'
    )

    # Search and filter parameters
    search = request.GET.get('q', '').strip()
    industry_id = request.GET.get('industry', '')
    branch_id = request.GET.get('branch', '')
    stage_id = request.GET.get('stage', '')
    agent_id = request.GET.get('agent', '')

    # Search
    if search:
        leads = leads.filter(
            Q(full_name__icontains=search) |
            Q(phone__icontains=search) |
            Q(email__icontains=search)
        )

    # Industry filter
    if industry_id.isdecimal():
        leads = leads.filter(industry_id=industry_id)

    # Branch filter
    if branch_id.isdecimal():
        leads = leads.filter(branch_id=branch_id)

    # Stage filter
    if stage_id.isdecimal():
        leads = leads.filter(stage_id=stage_id)

    # Agent filter
    if agent_id.isdecimal():
        leads = leads.filter(assigned_to_id=agent_id)

    # Filter options
    industries = Industry.objects.filter(
        is_active=True
    ).order_by('name')

    stages = LeadStage.objects.filter(
        is_active=True
    ).select_related('industry').order_by(
        'industry__name', 'order'
    )

    branches = Branch.objects.filter(
        is_active=True
    ).order_by('name')

    agents = User.objects.filter(
        is_active=True,
        userprofile__role=UserProfile.Role.AGENT
    ).order_by('username')

    # Restrict filter options
    if role == 'Manager':
        branches = branches.filter(pk=profile.branch_id)
        agents = agents.filter(
            userprofile__branch_id=profile.branch_id
        ) if profile.branch_id else agents.none()

    elif role == 'Agent':
        branches = branches.filter(
            pk__in=visible_leads.values('branch_id')
        )
        agents = agents.filter(pk=user.pk)

    # Ordering and pagination
    leads = leads.order_by('-created_at', '-pk')

    paginator = Paginator(leads, 15)

    page_obj = paginator.get_page(
        request.GET.get('page')
    )

    # Preserve filters during pagination
    query_params = request.GET.copy()
    query_params.pop('page', None)

    context = {
        'role': role,
        'branch': branch,

        'leads': page_obj.object_list,
        'page_obj': page_obj,

        'total_leads': visible_leads.count(),
        'filtered_count': paginator.count,

        'industries': industries,
        'branches': branches,
        'stages': stages,
        'agents': agents,

        'search': search,
        'selected_industry': industry_id,
        'selected_branch': branch_id,
        'selected_stage': stage_id,
        'selected_agent': agent_id,

        'filter_query': query_params.urlencode(),
    }

    return render(
        request,
        'crm/lead_management.html',
        context
    )

    return render(
        request,
        'crm/lead_management.html',
        context
    )

@login_required
def lead_create(request):

    user = request.user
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
            UserProfile.Role.AGENT,
        ] and not profile.branch_id:
            raise PermissionDenied('Branch assignment required.')

    if request.method == 'POST':

        form = LeadForm(request.POST, user=user)

        if form.is_valid():

            with transaction.atomic():

                lead = form.save(commit=False)
                lead.created_by = user
                lead.save()

                ActivityLog.objects.create(
                    lead=lead,
                    performed_by=user,
                    action='LEAD_CREATED',
                    description=f'Lead {lead.full_name} created.'
                )

            return redirect('crm:lead_management')

    else:
        form = LeadForm(user=user)

    return render(request, 'crm/lead_form.html', {
        'form': form,
        'page_title': 'Create New Lead',
    })

@login_required
def lead_detail(request, pk):

    lead = get_object_or_404(
        get_visible_leads(request.user),
        pk=pk
    )

    followups = lead.followups.all()

    profile = getattr(request.user, 'userprofile', None)

    if not request.user.is_superuser and profile:
        if profile.role == UserProfile.Role.AGENT:
            followups = followups.filter(
                assigned_to=request.user
            )

    context = {
        'lead': lead,
        'followups': followups.order_by('-scheduled_at'),
        'documents': lead.documents.all(),
        'activities': lead.activities.all(),
    }

    return render(
        request,
        'crm/lead_detail.html',
        context
    )


@login_required
def lead_edit(request, pk):

    user = request.user

    lead = get_object_or_404(
        get_visible_leads(user),
        pk=pk
    )

    if request.method == 'POST':

        form = LeadForm(
            request.POST,
            instance=lead,
            user=user
        )

        if form.is_valid():

            with transaction.atomic():

                lead = form.save()

                ActivityLog.objects.create(
                    lead=lead,
                    performed_by=user,
                    action='LEAD_UPDATED',
                    description=f'Lead {lead.full_name} updated.'
                )

            return redirect(
                'crm:lead_detail',
                pk=lead.pk
            )

    else:

        form = LeadForm(
            instance=lead,
            user=user
        )

    return render(request, 'crm/lead_form.html', {
        'form': form,
        'page_title': 'Edit Lead',
    })