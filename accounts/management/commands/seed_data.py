"""
Management command to seed the database with sample data for testing.

Usage:
    python manage.py seed_data
"""

from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import User
from products.models import Category, Product
from warehouses.models import Warehouse
from inventory.models import InventoryItem
from transactions.models import InventoryTransaction


class Command(BaseCommand):
    help = 'Seeds the database with sample data for development and testing.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE('[*] Seeding database...'))

        # ── Users ──────────────────────────────────────
        self.stdout.write('  Creating users...')
        admin_user, _ = User.objects.get_or_create(
            email='admin@warehouse.com',
            defaults={
                'username': 'admin',
                'first_name': 'System',
                'last_name': 'Administrator',
                'role': 'ADMIN',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        admin_user.set_password('admin123')
        admin_user.save()

        manager_user, _ = User.objects.get_or_create(
            email='manager@warehouse.com',
            defaults={
                'username': 'manager',
                'first_name': 'Warehouse',
                'last_name': 'Manager',
                'role': 'MANAGER',
                'is_staff': True,
            }
        )
        manager_user.set_password('manager123')
        manager_user.save()

        staff_user, _ = User.objects.get_or_create(
            email='staff@warehouse.com',
            defaults={
                'username': 'staff',
                'first_name': 'Inventory',
                'last_name': 'Staff',
                'role': 'STAFF',
            }
        )
        staff_user.set_password('staff123')
        staff_user.save()

        self.stdout.write(self.style.SUCCESS(
            '    [OK] Created 3 users: admin, manager, staff'
        ))

        # ── Categories ─────────────────────────────────
        self.stdout.write('  Creating categories...')
        categories_data = [
            {'name': 'Electronics', 'description': 'Electronic devices, components, and accessories'},
            {'name': 'Office Supplies', 'description': 'Stationery, paper, pens, and office equipment'},
            {'name': 'Furniture', 'description': 'Desks, chairs, shelving, and storage units'},
            {'name': 'Raw Materials', 'description': 'Raw materials for manufacturing processes'},
            {'name': 'Safety Equipment', 'description': 'PPE, fire extinguishers, and safety gear'},
        ]
        categories = {}
        for cat_data in categories_data:
            cat, _ = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults={'description': cat_data['description']}
            )
            categories[cat.name] = cat

        self.stdout.write(self.style.SUCCESS(
            f'    [OK] Created {len(categories)} categories'
        ))

        # ── Products ───────────────────────────────────
        self.stdout.write('  Creating products...')
        products_data = [
            # Electronics
            {'name': 'Laptop - Dell Inspiron 15', 'sku': 'ELEC-001', 'category': 'Electronics', 'unit_price': 55000.00, 'unit_of_measure': 'PIECE', 'reorder_level': 5},
            {'name': 'Wireless Mouse', 'sku': 'ELEC-002', 'category': 'Electronics', 'unit_price': 800.00, 'unit_of_measure': 'PIECE', 'reorder_level': 20},
            {'name': 'USB-C Hub Adapter', 'sku': 'ELEC-003', 'category': 'Electronics', 'unit_price': 2500.00, 'unit_of_measure': 'PIECE', 'reorder_level': 15},
            # Office Supplies
            {'name': 'A4 Printing Paper (Ream)', 'sku': 'OFFC-001', 'category': 'Office Supplies', 'unit_price': 350.00, 'unit_of_measure': 'PACK', 'reorder_level': 50},
            {'name': 'Ball Point Pen (Box of 10)', 'sku': 'OFFC-002', 'category': 'Office Supplies', 'unit_price': 120.00, 'unit_of_measure': 'BOX', 'reorder_level': 30},
            {'name': 'Whiteboard Marker Set', 'sku': 'OFFC-003', 'category': 'Office Supplies', 'unit_price': 250.00, 'unit_of_measure': 'SET', 'reorder_level': 20},
            # Furniture
            {'name': 'Ergonomic Office Chair', 'sku': 'FURN-001', 'category': 'Furniture', 'unit_price': 12000.00, 'unit_of_measure': 'PIECE', 'reorder_level': 3},
            {'name': 'Standing Desk (Adjustable)', 'sku': 'FURN-002', 'category': 'Furniture', 'unit_price': 25000.00, 'unit_of_measure': 'PIECE', 'reorder_level': 2},
            {'name': 'Metal Storage Shelf', 'sku': 'FURN-003', 'category': 'Furniture', 'unit_price': 5500.00, 'unit_of_measure': 'PIECE', 'reorder_level': 5},
            # Raw Materials
            {'name': 'Copper Wire (Roll - 100m)', 'sku': 'RAWM-001', 'category': 'Raw Materials', 'unit_price': 4200.00, 'unit_of_measure': 'METER', 'reorder_level': 10},
            {'name': 'Steel Sheet (1m x 2m)', 'sku': 'RAWM-002', 'category': 'Raw Materials', 'unit_price': 3800.00, 'unit_of_measure': 'PIECE', 'reorder_level': 8},
            {'name': 'Industrial Adhesive (5L)', 'sku': 'RAWM-003', 'category': 'Raw Materials', 'unit_price': 1500.00, 'unit_of_measure': 'LITER', 'reorder_level': 12},
            # Safety Equipment
            {'name': 'Safety Helmet', 'sku': 'SAFE-001', 'category': 'Safety Equipment', 'unit_price': 650.00, 'unit_of_measure': 'PIECE', 'reorder_level': 25},
            {'name': 'Fire Extinguisher (5kg)', 'sku': 'SAFE-002', 'category': 'Safety Equipment', 'unit_price': 2200.00, 'unit_of_measure': 'PIECE', 'reorder_level': 5},
            {'name': 'Safety Goggles', 'sku': 'SAFE-003', 'category': 'Safety Equipment', 'unit_price': 350.00, 'unit_of_measure': 'PIECE', 'reorder_level': 30},
        ]
        products = {}
        for prod_data in products_data:
            cat = categories[prod_data.pop('category')]
            prod, _ = Product.objects.get_or_create(
                sku=prod_data['sku'],
                defaults={**prod_data, 'category': cat}
            )
            products[prod.sku] = prod

        self.stdout.write(self.style.SUCCESS(
            f'    [OK] Created {len(products)} products'
        ))

        # ── Warehouses ─────────────────────────────────
        self.stdout.write('  Creating warehouses...')
        warehouses_data = [
            {'name': 'Central Distribution Hub', 'code': 'WH-001', 'address': '123 Industrial Area, Phase 1', 'city': 'Mumbai', 'state': 'Maharashtra', 'manager': manager_user},
            {'name': 'North Region Store', 'code': 'WH-002', 'address': '456 Logistics Park, Sector 62', 'city': 'Noida', 'state': 'Uttar Pradesh', 'manager': manager_user},
            {'name': 'South Region Store', 'code': 'WH-003', 'address': '789 Electronic City, Phase 2', 'city': 'Bangalore', 'state': 'Karnataka', 'manager': None},
        ]
        warehouses = {}
        for wh_data in warehouses_data:
            wh, _ = Warehouse.objects.get_or_create(
                code=wh_data['code'],
                defaults=wh_data
            )
            warehouses[wh.code] = wh

        self.stdout.write(self.style.SUCCESS(
            f'    [OK] Created {len(warehouses)} warehouses'
        ))

        # ── Inventory & Transactions ───────────────────
        self.stdout.write('  Creating inventory and transactions...')
        stock_operations = [
            # Central Hub - well stocked
            ('ELEC-001', 'WH-001', 'STOCK_IN', 50),
            ('ELEC-002', 'WH-001', 'STOCK_IN', 100),
            ('ELEC-003', 'WH-001', 'STOCK_IN', 40),
            ('OFFC-001', 'WH-001', 'STOCK_IN', 200),
            ('OFFC-002', 'WH-001', 'STOCK_IN', 80),
            ('FURN-001', 'WH-001', 'STOCK_IN', 15),
            ('SAFE-001', 'WH-001', 'STOCK_IN', 60),
            ('SAFE-002', 'WH-001', 'STOCK_IN', 20),
            # North Region - some items
            ('ELEC-001', 'WH-002', 'STOCK_IN', 20),
            ('OFFC-001', 'WH-002', 'STOCK_IN', 100),
            ('RAWM-001', 'WH-002', 'STOCK_IN', 30),
            ('RAWM-002', 'WH-002', 'STOCK_IN', 25),
            ('SAFE-003', 'WH-002', 'STOCK_IN', 50),
            # South Region - low stock scenario
            ('ELEC-002', 'WH-003', 'STOCK_IN', 10),
            ('FURN-002', 'WH-003', 'STOCK_IN', 5),
            ('RAWM-003', 'WH-003', 'STOCK_IN', 15),
            # Some stock-out transactions
            ('ELEC-001', 'WH-001', 'STOCK_OUT', 12),
            ('OFFC-001', 'WH-001', 'STOCK_OUT', 45),
            ('ELEC-002', 'WH-003', 'STOCK_OUT', 7),   # Will leave 3 (low stock!)
            ('FURN-002', 'WH-003', 'STOCK_OUT', 4),    # Will leave 1 (low stock!)
        ]

        txn_count = 0
        for sku, wh_code, txn_type, qty in stock_operations:
            product = products[sku]
            warehouse = warehouses[wh_code]

            # Get or create inventory item
            inv_item, _ = InventoryItem.objects.get_or_create(
                product=product,
                warehouse=warehouse,
                defaults={'quantity': 0}
            )

            # Update quantity
            if txn_type == 'STOCK_IN':
                inv_item.quantity += qty
            elif txn_type == 'STOCK_OUT':
                inv_item.quantity = max(0, inv_item.quantity - qty)
            inv_item.save()

            # Create transaction record
            InventoryTransaction.objects.create(
                transaction_type=txn_type,
                product=product,
                warehouse=warehouse,
                quantity=qty,
                notes=f'Seed data: {txn_type} of {qty} units',
                performed_by=admin_user,
            )
            txn_count += 1

        self.stdout.write(self.style.SUCCESS(
            f'    [OK] Created {txn_count} inventory transactions'
        ))

        inv_count = InventoryItem.objects.count()
        low_stock = InventoryItem.objects.filter(
            quantity__lte=models_F('product__reorder_level')
        ).count()

        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('=' * 50))
        self.stdout.write(self.style.SUCCESS('[SUCCESS] Database seeded successfully!'))
        self.stdout.write(self.style.SUCCESS('=' * 50))
        self.stdout.write('')
        self.stdout.write(f'  Summary:')
        self.stdout.write(f'     Users:         3 (admin, manager, staff)')
        self.stdout.write(f'     Categories:    {len(categories)}')
        self.stdout.write(f'     Products:      {len(products)}')
        self.stdout.write(f'     Warehouses:    {len(warehouses)}')
        self.stdout.write(f'     Inventory:     {inv_count} items')
        self.stdout.write(f'     Transactions:  {txn_count}')
        self.stdout.write(f'     Low Stock:     {low_stock} items')
        self.stdout.write('')
        self.stdout.write('  Login Credentials:')
        self.stdout.write('     Admin:   admin@warehouse.com / admin123')
        self.stdout.write('     Manager: manager@warehouse.com / manager123')
        self.stdout.write('     Staff:   staff@warehouse.com / staff123')
        self.stdout.write('')


# Need F expression for low-stock query
from django.db.models import F as models_F
