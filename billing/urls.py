from django.urls import path
from .views import (
    InvoiceListCreateView, InvoiceDetailView, InvoicePrintView,
)

urlpatterns = [
    path('invoices/', InvoiceListCreateView.as_view()),
    path('invoices/<int:pk>/', InvoiceDetailView.as_view()),
    path('invoices/<int:pk>/print/', InvoicePrintView.as_view(), name='invoice-print'),
]