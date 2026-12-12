from decimal import Decimal
from django.core.management.base import BaseCommand
from store.models import Category, Product

CATEGORIES = ["Sneakers", "Running", "Boots", "Sandals"]

PRODUCTS = [
    ("Court Classic", "Sneakers", "Nova", "White", "Clean leather sneaker for everyday wear.", "69.00", 15),
    ("Street Hi-Top", "Sneakers", "Nova", "Black", "High-top sneaker with a padded collar.", "84.50", 8),
    ("AeroRun 2", "Running", "Stride", "Blue", "Light mesh running shoe with soft cushioning.", "99.00", 20),
    ("TrailBlazer", "Running", "Stride", "Orange", "Grippy trail shoe for rough paths.", "119.00", 5),
    ("Ranger Boot", "Boots", "Ridge", "Brown", "Sturdy leather boot for cold and wet days.", "139.00", 6),
    ("City Chelsea", "Boots", "Ridge", "Black", "Smooth Chelsea boot, easy to slip on.", "129.00", 0),
    ("Beach Slide", "Sandals", "Wave", "Navy", "Quick-dry slide for the beach or pool.", "24.00", 40),
    ("Summer Strap", "Sandals", "Wave", "Tan", "Adjustable strap sandal with arch support.", "39.00", 12),
]


class Command(BaseCommand):
    help = "Add sample shoe categories and products (safe to run more than once)."

    def handle(self, *args, **options):
        cats = {}
        for name in CATEGORIES:
            cats[name], _ = Category.objects.get_or_create(
                name=name, defaults={"slug": name.lower()}
            )
        for name, cat, brand, color, desc, price, stock in PRODUCTS:
            Product.objects.get_or_create(
                slug=name.lower().replace(" ", "-"),
                defaults=dict(
                    category=cats[cat], name=name, brand=brand, color=color,
                    description=desc, price=Decimal(price), stock=stock,
                ),
            )
        self.stdout.write(self.style.SUCCESS("Sample shoes added."))
