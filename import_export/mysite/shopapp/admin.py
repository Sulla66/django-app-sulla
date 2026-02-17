from django.contrib import admin, messages
from django.db.models import QuerySet
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render, redirect
from django.urls import path

from .common import save_csv_products
from .models import Product, Order, ProductImage
from .admin_mixins import ExportAsCSVMixin
from .forms import CSVImportForm, ImportOrdersForm

import csv
import json
import xml.etree.ElementTree as ET


class OrderInline(admin.TabularInline):
    model = Product.orders.through


class ProductInline(admin.StackedInline):
    model = ProductImage


class OrderProductInline(admin.TabularInline):
    model = Order.products.through
    verbose_name = "Product in order"
    verbose_name_plural = "Products in order"


@admin.action(description="Archive products")
def mark_archived(modeladmin: admin.ModelAdmin, request: HttpRequest,
                  queryset: QuerySet):
    queryset.update(archived=True)


@admin.action(description="Unarchive products")
def mark_unarchived(modeladmin: admin.ModelAdmin, request: HttpRequest,
                    queryset: QuerySet):
    queryset.update(archived=False)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin, ExportAsCSVMixin):
    change_list_template = "shopapp/products_changelist.html"
    actions = [
        mark_archived,
        mark_unarchived,
        "export_csv",
    ]
    inlines = [
        OrderInline,
        ProductInline,
    ]
    list_display = "pk", "name", "description_short", "price", "discount", "archived"
    list_display_links = "pk", "name"
    ordering = "-name", "pk"
    search_fields = "name", "description"
    fieldsets = [
        (None, {
            "fields": ("name", "description"),
        }),
        ("Price options", {
            "fields": ("price", "discount"),
            "classes": ("wide", "collapse"),
        }),
        ("Images", {
            "fields": ("preview",),
        }),
        ("Extra options", {
            "fields": ("archived",),
            "classes": ("collapse",),
            "description": "Extra options. Field 'archived' is for soft delete",
        })
    ]

    def description_short(self, obj: Product) -> str:
        if len(obj.description) < 48:
            return obj.description
        return obj.description[:48] + "..."

    # def import_csv(self, request: HttpRequest) -> HttpResponse:
    #     form = CSVImportForm()
    #     context = {
    #         "form": form,
    #     }
    #     return render(request, "admin/csv_form.html", context)

    def import_csv(self, request: HttpRequest) -> HttpResponse:
        if request.method == "GET":
            form = CSVImportForm()
            context = {
                "form": form,
            }
            return render(request, "admin/csv_form.html", context)

        form = CSVImportForm(request.POST, request.FILES)
        if not form.is_valid():
            context = {
                "form": form,
            }
            return render(request, "admin/csv_form.html", context, status=400)

        save_csv_products(
            file=form.files["csv_file"].file,
            encoding=request.encoding,
        )
        self.message_user(request, "Data from CSV was imported")
        return redirect("..")

    def get_urls(self):
        urls = super().get_urls()
        new_urls = [
            path(
                "import-products-csv/",
                self.import_csv,
                name="import_products_csv",
            ),
        ]
        return new_urls + urls


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    change_list_template = "shopapp/orders_changelist.html"
    inlines = [
        OrderProductInline,
    ]
    list_display = "delivery_address", "promocode", "created_at", "user_verbose"

    def get_queryset(self, request):
        return Order.objects.select_related("user").prefetch_related(
            "products")

    def user_verbose(self, obj: Order) -> str:
        return obj.user.first_name or obj.user.username

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                'import-orders/',
                self.import_orders,
                name='import_orders',
            ),
        ]
        return custom_urls + urls

    def import_orders(self, request):
        if request.method == 'GET':
            form = ImportOrdersForm()
            context = {
                'form': form,
                'title': 'Импорт заказов'
            }
            return render(request, 'admin/csv_form.html', context)

        form = ImportOrdersForm(request.POST, request.FILES)
        if not form.is_valid():
            context = {
                'form': form,
                'title': 'Импорт заказов'
            }
            return render(request, 'admin/csv_form.html', context, status=400)

        file = request.FILES['file']
        file_type = form.cleaned_data['file_type']

        try:
            if file_type == 'csv':
                self.import_orders_from_csv(file)
            elif file_type == 'json':
                self.import_orders_from_json(file)
            elif file_type == 'xml':
                self.import_orders_from_xml(file)

            self.message_user(request,
                              f"Заказы успешно импортированы из {file_type.upper()} файла",
                              messages.SUCCESS)
        except Exception as e:
            self.message_user(request, f"Ошибка при импорте: {str(e)}",
                              messages.ERROR)

        return redirect('..')

    def import_orders_from_csv(self, file):
        decoded_file = file.read().decode('utf-8').splitlines()
        reader = csv.DictReader(decoded_file)

        for row in reader:
            user_id = int(row.get('user_id', 1))
            product_ids = row.get('product_ids', '')
            product_id_list = []

            if product_ids:
                for pid in product_ids.split(','):
                    if pid:
                        product_id_list.append(int(pid))

            order = Order.objects.create(
                delivery_address=row.get('delivery_address', ''),
                promocode=row.get('promocode', ''),
                user_id=user_id
            )

            if product_id_list:
                products = Product.objects.filter(id__in=product_id_list)
                order.products.set(products)

    def import_orders_from_json(self, file):
        data = json.loads(file.read().decode('utf-8'))

        for item in data:
            user_id = item.get('user_id', 1)
            product_ids = item.get('product_ids', [])

            order = Order.objects.create(
                delivery_address=item.get('delivery_address', ''),
                promocode=item.get('promocode', ''),
                user_id=user_id
            )

            if product_ids:
                products = Product.objects.filter(id__in=product_ids)
                order.products.set(products)

    def import_orders_from_xml(self, file):
        tree = ET.parse(file)
        root = tree.getroot()

        for order_elem in root.findall('order'):
            user_id_text = order_elem.findtext('user_id', '1')
            user_id = int(user_id_text)

            product_ids_elem = order_elem.find('product_ids')
            product_ids = []

            if product_ids_elem is not None and product_ids_elem.text:
                for pid in product_ids_elem.text.split(','):
                    if pid:
                        product_ids.append(int(pid))

            order = Order.objects.create(
                delivery_address=order_elem.findtext('delivery_address', ''),
                promocode=order_elem.findtext('promocode', ''),
                user_id=user_id
            )

            if product_ids:
                products = Product.objects.filter(id__in=product_ids)
                order.products.set(products)