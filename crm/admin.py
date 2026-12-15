from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import (
    Industry,
    Branch,
    UserProfile,
    LeadStage,
    Lead,
    FollowUp,
    DocumentChecklist,
    ActivityLog,
)

admin.site.register(Industry, ModelAdmin)
admin.site.register(Branch, ModelAdmin)
admin.site.register(UserProfile, ModelAdmin)
admin.site.register(LeadStage, ModelAdmin)
admin.site.register(Lead, ModelAdmin)
admin.site.register(FollowUp, ModelAdmin)
admin.site.register(DocumentChecklist, ModelAdmin)
admin.site.register(ActivityLog, ModelAdmin)