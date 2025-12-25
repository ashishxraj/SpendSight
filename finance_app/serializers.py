from rest_framework import serializers
from .models import Transaction

class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = ['id', 'date', 'description', 'amount', 'category', 'type', 'timestamp', 'currency']
        read_only_fields = ['id', 'timestamp']
    
    def validate(self, data):
        # Validate based on type
        if data['type'] == 'income' and data['category'] not in dict(Transaction.INCOME_CATEGORIES):
            raise serializers.ValidationError("Invalid category for income")
        elif data['type'] == 'expense' and data['category'] not in dict(Transaction.EXPENSE_CATEGORIES):
            raise serializers.ValidationError("Invalid category for expense")
        
        if data['amount'] <= 0:
            raise serializers.ValidationError("Amount must be positive")
        
        return data