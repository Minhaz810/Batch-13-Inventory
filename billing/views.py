from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import SessionAuthentication
from rest_framework import status
from django.template.loader import render_to_string
from django.http import HttpResponse
from django.db.models import Count
from .models import Invoice
from .serializers import InvoiceSerializer
from inventory.models import Product


class InvoiceListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        invoices = Invoice.objects.filter(company=request.user.company).prefetch_related('items')
        return Response(InvoiceSerializer(invoices, many=True).data)

    def post(self, request):
        serializer = InvoiceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(company=request.user.company, created_by=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class InvoiceDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_object(self, pk, request):
        try:
            return Invoice.objects.get(pk=pk, company=request.user.company)
        except Invoice.DoesNotExist:
            return None

    def get(self, request, pk):
        obj = self.get_object(pk, request)
        if not obj:
            return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        return Response(InvoiceSerializer(obj).data)

    def put(self, request, pk):
        obj = self.get_object(pk, request)
        if not obj:
            return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = InvoiceSerializer(obj, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def patch(self, request, pk):
        obj = self.get_object(pk, request)
        if not obj:
            return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        serializer = InvoiceSerializer(obj, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, pk):
        obj = self.get_object(pk, request)
        if not obj:
            return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        obj.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class InvoicePrintView(APIView):
    """Printable invoice page (no PDF library needed).

    Returns a print-optimised HTML document; the browser turns it into a PDF
    via its own print dialog (Cmd/Ctrl+P -> Save as PDF).

    Because a browser cannot send an Authorization header when the URL is opened
    directly, the access token may be passed as `?token=<access token>`.
    Add `?auto=0` to skip the automatic print dialog.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            invoice = (
                Invoice.objects
                .select_related('customer', 'company', 'created_by')
                .prefetch_related('items__product')
                .get(pk=pk, company=request.user.company)
            )
        except Invoice.DoesNotExist:
            return Response({'error': 'Not found'}, status=status.HTTP_404_NOT_FOUND)

        html_string = render_to_string('invoice_pdf.html', {
            'invoice': invoice,
            'company': invoice.company,
            'auto_print': request.query_params.get('auto', '1') != '0',
        })

        response = HttpResponse(html_string, content_type='text/html; charset=utf-8')
        response['Content-Disposition'] = f'inline; filename="{invoice.invoice_number}.html"'
        return response
