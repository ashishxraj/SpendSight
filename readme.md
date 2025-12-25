# 📊 SpendSight — Personal Finance Dashboard

A personal finance management dashboard built with Django and Django REST Framework. Track expenses, manage income, analyze spending patterns, and import bank statements.

## ✨ Features

### 📈 Core features
- Income & expense tracking (add, edit, delete, categorize)
- Real-time analytics and visual dashboard
- Multi-bank statement import (10+ Indian banks)
- CSV export
- Responsive UI

<!-- ### 🏦 Bank statement import
- Auto bank detection
- Supported banks:
  - HDFC Bank
  - ICICI Bank
  - State Bank of India (SBI)
  - Axis Bank
  - Kotak Mahindra Bank
  - PayTM Payments Bank
  - Citibank
  - Standard Chartered
  - Yes Bank
  - American Express
  - Generic CSV/Excel -->

### 📊 Financial analytics
- Net savings calculation
- Daily spending average (burn rate)
- Highest spending days & categories
- Category-wise breakdown
- Income vs expense comparison

## 🚀 Quick start

### Prerequisites
- Python 3.8+
- pip

### Installation

1. Clone the repository
```bash
git clone https://github.com/ashishxraj/SpendSight
cd SpendSight
```

2. Create virtual environment
```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS / Linux
source venv/bin/activate
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

4. Run migrations
```bash
python manage.py migrate
```

5. (Optional) Create superuser
```bash
python manage.py createsuperuser
```

6. Run development server
```bash
python manage.py runserver
```

7. Access the application
- Dashboard: http://localhost:8000/
- Admin: http://localhost:8000/admin/
- API docs: http://localhost:8000/api/

## 📁 Project structure

```
SpendSight/
├── finance_app/
│   ├── models.py
│   ├── admin.py
│   ├── serializers.py
│   ├── bank_parsers.py
│   ├── apps.py
│   ├── views.py
│   ├── tests.py
│   ├── urls.py
│   └── templates/
│       └── finance_app/
│           ├── index.html
│           └── import.html
│   └── static/
│       ├── script.js
│       └── style.css
├── finance_dashboard/                    # project settings
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── manage.py
├── db.sqlite3
├── requirements.txt
└── README.md
```

## 🔧 Configuration

### Environment variables
Create a `.env` file in the project root:
```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

### Database
Default is SQLite. For PostgreSQL / MySQL, update `settings.py`:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'finance_db',
        'USER': 'your_user',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

## 📚 API endpoints

Transactions
- GET  /api/transactions/         — List transactions
- POST /api/transactions/         — Create transaction
- GET  /api/transactions/{id}/    — Retrieve transaction
- PUT  /api/transactions/{id}/    — Update transaction
- DELETE /api/transactions/{id}/  — Delete transaction

Analytics
- GET /api/analytics/summary/  
- GET /api/analytics/summary/?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD

Import
- GET  /import/                   — Import UI
- POST /api/import/               — Import bank statements
- POST /api/import/preview/       — Preview import
- GET  /api/import/history/       — Import history
- GET  /api/banks/                — Supported banks

Export & categories
- GET /api/export/csv/            — Export transactions as CSV
- GET /api/categories/            — List categories

Query examples
```bash
# Filter by type
/api/transactions/?type=expense

# Filter by category
/api/transactions/?category=Food%20%26%20Dining

# Date range
/api/transactions/?start_date=2024-01-01&end_date=2024-01-31

# Search description
/api/transactions/?search=uber
```

## 💰 Transaction categories

Income
- Salary
- Freelance
- Refunds/Cashbacks
- Other Income

Expenses
- Food & Dining
- Transport
- Shopping
- Bills & Utilities
- Education / Learning
- Household and Transfers
- Entertainment
- Health
- Miscellaneous

## 📤 Importing bank statements

1. Export statement from your bank (CSV recommended)
2. Go to http://localhost:8000/import/
3. Upload file (drag & drop or select)
4. Select bank or use Auto Detect
5. Preview parsed data
6. Import transactions

Supported formats: CSV, XLS, XLSX. Common delimiters: comma, tab, semicolon. Encodings: UTF-8, Latin-1, Windows-1252, ISO-8859-1.

## 🎨 Customization

### Adding a bank parser
1. Add a parser class in `bank_parsers.py`:
```python
class NewBankParser(GenericCSVParser):
    def parse(self, file_content):
        # parsing logic
        pass
```
2. Add to factory mapping:
```python
parsers = {
    # ... existing parsers
    'new_bank': NewBankParser,
}
```
3. Update `BANK_CHOICES` in `models.py`.

### Adding categories
Update `INCOME_CATEGORIES` and `EXPENSE_CATEGORIES` in `models.py`.

### Templates & styling
Edit templates in `finance_app/templates/finance_app/`:
- index.html — Main dashboard
- import.html — Import page

## 🔒 Security notes

For production:
- Change SECRET_KEY
- Set DEBUG = False
- Configure ALLOWED_HOSTS
- Use HTTPS
- Configure CORS and authentication
- Use a production database
- Add rate limiting

CORS example in `settings.py`:
```python
CORS_ALLOWED_ORIGINS = [
    "https://yourdomain.com",
    "http://localhost:3000",
]
CORS_ALLOW_ALL_ORIGINS = False
```

## 🐛 Troubleshooting

Common issues
- Encoding errors on import: save file as UTF-8 or use CSV
- Incorrect categorization: check selected parser and file format
- Migration errors:
```bash
python manage.py makemigrations
python manage.py migrate --run-syncdb
```
- Static files not loading:
```bash
python manage.py collectstatic
```

Enable `DEBUG = True` in development for detailed errors.

## 📊 Database schema (summary)

Transaction
```json
{
  "id": "UUID",
  "date": "Date",
  "description": "String",
  "amount": "Decimal",
  "category": "String",
  "type": "income|expense",
  "currency": "String (default: INR)",
  "imported_from": "ForeignKey to ImportHistory",
  "timestamp": "DateTime"
}
```

ImportHistory
```json
{
  "id": "UUID",
  "file_name": "String",
  "bank_type": "String",
  "total_records": "Integer",
  "imported_records": "Integer",
  "failed_records": "Integer",
  "status": "String",
  "errors": "JSON Array",
  "created_at": "DateTime"
}
```

## 📈 Deployment

### Docker
```dockerfile
# Dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
RUN python manage.py collectstatic --noinput

CMD ["gunicorn", "SpendSight.wsgi:application", "--bind", "0.0.0.0:8000"]
```

### Traditional deployment
1. Set up web server (Nginx/Apache)
2. Configure WSGI (Gunicorn/uWSGI)
3. Configure database and static files
4. Set up SSL and environment variables

## 🤝 Contributing
- Fork the repository
- Create a branch
- Commit and push changes
- Open a pull request

Guidelines:
- Follow PEP 8
- Write tests for new features
- Update documentation

## 📄 License
MIT — see LICENSE file.

## 🙏 Acknowledgments
- Built with Django & Django REST Framework
- Icons from Font Awesome
- Tailwind CSS color palette inspiration

## 📞 Support
- Check Troubleshooting
- Open an issue