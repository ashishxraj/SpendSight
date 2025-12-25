from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'transactions', views.TransactionViewSet, basename='transaction')

urlpatterns = [
    path('api/', include(router.urls)),
    path('api/analytics/summary/', views.AnalyticsView.as_view(), name='analytics'),
    path('api/export/csv/', views.ExportCSVView.as_view(), name='export_csv'),
    path('api/categories/', views.CategoryListView.as_view(), name='categories'),
    path('', views.index_view, name='index'),
]