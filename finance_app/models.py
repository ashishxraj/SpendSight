from django.db import models
import uuid

class Transaction(models.Model):
    TYPE_CHOICES = [
        ('income', 'Income'),
        ('expense', 'Expense'),
    ]
    
    INCOME_CATEGORIES = [
        ('Salary', 'Salary'),
        ('Freelance', 'Freelance'),
        ('Refunds/Cashbacks', 'Refunds/Cashbacks'),
        ('Other Income', 'Other Income'),
    ]
    
    EXPENSE_CATEGORIES = [
        ('Food & Dining', 'Food & Dining'),
        ('Transport', 'Transport'),
        ('Shopping', 'Shopping'),
        ('Bills & Utilities', 'Bills & Utilities'),
        ('Education / Learning', 'Education / Learning'),
        ('Household and Transfers', 'Household and Transfers'),
        ('Entertainment', 'Entertainment'),
        ('Health', 'Health'),
        ('Miscellaneous', 'Miscellaneous'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    date = models.DateField()
    description = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=50)
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    timestamp = models.DateTimeField(auto_now_add=True)
    currency = models.CharField(max_length=3, default='INR')
    
    class Meta:
        ordering = ['-date', '-timestamp']
    
    def __str__(self):
        return f"{self.type.capitalize()}: {self.description} ({self.amount})"