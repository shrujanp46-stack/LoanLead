
from django.db import models
from django.contrib.auth.models import User


class Lead(models.Model):

    class LoanType(models.TextChoices):
        PERSONAL = "PERSONAL", "Personal Loan"
        HOME = "HOME", "Home Loan"
        BUSINESS = "BUSINESS", "Business Loan"
        VEHICLE = "VEHICLE", "Vehicle Loan"
        EDUCATION = "EDUCATION", "Education Loan"
        OTHER = "OTHER", "Other"

    class Status(models.TextChoices):
        NEW = "NEW", "New"
        CONTACTED = "CONTACTED", "Contacted"
        DOCUMENTATION = "DOCUMENTATION", "Documentation"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    created_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name="loan_leads"
    )

    customer_name = models.CharField(max_length=150)
    phone_number = models.CharField(max_length=15)
    email = models.EmailField(blank=True)

    loan_type = models.CharField(
        max_length=20,
        choices=LoanType.choices
    )

    loan_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEW
    )

    notes = models.TextField(blank=True)

    next_followup_date = models.DateField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.customer_name} - {self.loan_type}"


class FollowUp(models.Model):

    lead = models.ForeignKey(
        Lead,
        on_delete=models.CASCADE,
        related_name="followups"
    )

    followup_date = models.DateField()
    notes = models.TextField()
    next_followup_date = models.DateField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Follow-up: {self.lead.customer_name}"


class Document(models.Model):

    class DocumentType(models.TextChoices):
        AADHAAR = "AADHAAR", "Aadhaar"
        PAN = "PAN", "PAN Card"
        BANK_STATEMENT = "BANK", "Bank Statement"
        SALARY_SLIP = "SALARY", "Salary Slip"
        OTHER = "OTHER", "Other"

    lead = models.ForeignKey(
        Lead,
        on_delete=models.CASCADE,
        related_name="documents"
    )

    document_type = models.CharField(
        max_length=20,
        choices=DocumentType.choices
    )

    is_received = models.BooleanField(default=False)
    received_on = models.DateField(
        null=True,
        blank=True
    )

    def __str__(self):
        return f"{self.lead.customer_name} - {self.document_type}"
