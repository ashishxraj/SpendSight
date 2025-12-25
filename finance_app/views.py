from django.shortcuts import render
from django.http import JsonResponse, HttpResponse
from django.db.models import Sum, Count
from django.db.models.functions import TruncDate
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from collections import defaultdict
from datetime import datetime, timedelta
import csv
from io import StringIO

from .models import Transaction
from .serializers import TransactionSerializer

class TransactionViewSet(viewsets.ModelViewSet):
    queryset = Transaction.objects.all()
    serializer_class = TransactionSerializer
    
    def get_queryset(self):
        queryset = Transaction.objects.all()
        
        # Apply filters
        entry_type = self.request.query_params.get('type')
        category = self.request.query_params.get('category')
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        search = self.request.query_params.get('search')
        
        if entry_type:
            queryset = queryset.filter(type=entry_type)
        
        if category:
            queryset = queryset.filter(category=category)
        
        if start_date:
            queryset = queryset.filter(date__gte=start_date)
        
        if end_date:
            queryset = queryset.filter(date__lte=end_date)
        
        if search:
            queryset = queryset.filter(description__icontains=search)
        
        return queryset
    
    def create(self, request, *args, **kwargs):
        # Override to handle both income and expense creation
        return super().create(request, *args, **kwargs)

class AnalyticsView(APIView):
    def get(self, request):
        try:
            # Get filtered queryset
            queryset = Transaction.objects.all()
            
            # Apply filters if provided
            start_date = request.query_params.get('start_date')
            end_date = request.query_params.get('end_date')
            
            if start_date:
                queryset = queryset.filter(date__gte=start_date)
            if end_date:
                queryset = queryset.filter(date__lte=end_date)
            
            # Calculate totals
            expenses = queryset.filter(type='expense')
            incomes = queryset.filter(type='income')
            
            total_expenses = expenses.aggregate(total=Sum('amount'))['total'] or 0
            total_income = incomes.aggregate(total=Sum('amount'))['total'] or 0
            net_savings = total_income - total_expenses
            
            # Expense categories
            expense_categories = defaultdict(float)
            expense_by_cat = expenses.values('category').annotate(total=Sum('amount'))
            for item in expense_by_cat:
                expense_categories[item['category']] = float(item['total'])
            
            # Income categories
            income_categories = defaultdict(float)
            income_by_cat = incomes.values('category').annotate(total=Sum('amount'))
            for item in income_by_cat:
                income_categories[item['category']] = float(item['total'])
            
            # Daily averages and highest days
            daily_expenses = expenses.values('date').annotate(total=Sum('amount')).order_by('-total')
            daily_incomes = incomes.values('date').annotate(total=Sum('amount')).order_by('-total')
            
            highest_spending_day = daily_expenses.first()
            highest_income_day = daily_incomes.first()
            
            # Calculate daily average (burn rate)
            if daily_expenses:
                dates = [item['date'] for item in daily_expenses]
                if dates:
                    date_range = max(dates) - min(dates)
                    days = date_range.days + 1
                    daily_average = float(total_expenses) / days if days > 0 else 0
                else:
                    daily_average = 0
            else:
                daily_average = 0
            
            # Highest spending/income categories
            highest_spending_category = max(expense_categories.items(), key=lambda x: x[1]) if expense_categories else (None, 0)
            highest_income_category = max(income_categories.items(), key=lambda x: x[1]) if income_categories else (None, 0)
            
            return Response({
                "total_expenses": round(float(total_expenses), 2),
                "total_income": round(float(total_income), 2),
                "net_savings": round(float(net_savings), 2),
                "expense_categories": expense_categories,
                "income_categories": income_categories,
                "daily_average": round(daily_average, 2),
                "highest_spending_day": {
                    "date": highest_spending_day['date'].isoformat() if highest_spending_day else None,
                    "amount": round(float(highest_spending_day['total']), 2) if highest_spending_day else 0
                },
                "highest_income_day": {
                    "date": highest_income_day['date'].isoformat() if highest_income_day else None,
                    "amount": round(float(highest_income_day['total']), 2) if highest_income_day else 0
                },
                "highest_spending_category": {
                    "category": highest_spending_category[0],
                    "amount": round(highest_spending_category[1], 2)
                },
                "highest_income_category": {
                    "category": highest_income_category[0],
                    "amount": round(highest_income_category[1], 2)
                }
            })
            
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class ExportCSVView(APIView):
    def get(self, request):
        try:
            # Create a StringIO buffer for CSV
            buffer = StringIO()
            writer = csv.writer(buffer)
            
            # Write header
            writer.writerow(['ID', 'Date', 'Description', 'Category', 'Type', 'Amount', 'Currency'])
            
            # Get filtered data
            queryset = Transaction.objects.all().order_by('-date', '-timestamp')
            
            # Apply filters if provided
            entry_type = request.query_params.get('type')
            start_date = request.query_params.get('start_date')
            end_date = request.query_params.get('end_date')
            
            if entry_type:
                queryset = queryset.filter(type=entry_type)
            if start_date:
                queryset = queryset.filter(date__gte=start_date)
            if end_date:
                queryset = queryset.filter(date__lte=end_date)
            
            # Write data rows
            for transaction in queryset:
                writer.writerow([
                    transaction.id,
                    transaction.date.isoformat(),
                    transaction.description,
                    transaction.category,
                    transaction.type,
                    transaction.amount,
                    transaction.currency
                ])
            
            # Prepare response
            buffer.seek(0)
            response = HttpResponse(buffer, content_type='text/csv')
            response['Content-Disposition'] = f'attachment; filename=transactions_{datetime.now().strftime("%Y%m%d")}.csv'
            
            return response
            
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class CategoryListView(APIView):
    def get(self, request):
        return Response({
            "income_categories": dict(Transaction.INCOME_CATEGORIES),
            "expense_categories": dict(Transaction.EXPENSE_CATEGORIES),
        })

def index_view(request):
    """Serve the main application page."""
    return render(request, 'finance_app/index.html')