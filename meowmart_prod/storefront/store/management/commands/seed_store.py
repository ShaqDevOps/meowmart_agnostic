import os
from django.core.management.base import BaseCommand
from django.core.files import File
from store.models import Collection, Product, ProductImage


class Command(BaseCommand):
    help = "Seeds the database with sample collections, products, and images"

    def handle(self, *args, **options):
        self.stdout.write("Seeding database...")

        media_path = os.path.join(os.getcwd(), "media", "store", "images")

        # Collections
        collections = [
            "Litter Accessories",
            "Cat Beds",
            "Cat Toys",
            "Grooming Supplies",
            "Feeding Accessories",
            "Catnip Products",
        ]
        collection_objs = []
        for title in collections:
            c, _ = Collection.objects.get_or_create(title=title)
            collection_objs.append(c)
            self.stdout.write(f"✅ Created collection: {title}")

        # Products (title, slug, price, inventory, collection_id)
        products = [
            ("Anti-splash Litter Box", "anti-splash-litter-box", 15.00, 10, 1),
            ("DownyPaws Smart Cat Litter Odor Purifier",
             "downypaws-smart-cat-litter-odor-purifier", 30.00, 10, 1),
            ("Kattenbak Waterproof Pet Cat Litter Mat",
             "kattenbak-waterproof-pet-cat-litter-mat", 10.00, 10, 1),
            ("PETKIT PURA MAX Self Cleaning Litter Box",
             "petkit-pura-max-self-cleaning-litter-box", 650.00, 10, 1),
            ("Comfortable Breathable Cotton Cat Bed",
             "comfortable-breathable-cotton-cat-bed", 25.00, 10, 2),
            ("Feather Toys", "feather-toys", 3.50, 10, 3),
            ("Interactive Catnip Ball", "interactive-catnip-ball", 5.50, 10, 3),
            ("Soft Silicone Bath Brush", "soft-silicone-bath-brush", 5.00, 10, 4),
            ("Stainless Steel Cat Bowl", "stainless-steel-cat-bowl", 10.00, 10, 5),
            ("Natural Catnip Sticks", "natural-catnip-sticks", 2.00, 10, 6),
        ]

        # 🔍 Strict image finder
        def find_related_images(slug, media_path):
            related = []
            slug_variants = [
                slug.lower(),
                slug.lower().replace("_", "-"),
                slug.lower().replace("-", "_"),
            ]
            for f in os.listdir(media_path):
                lower_f = f.lower()
                # only include if filename starts with or clearly contains slug
                if any(
                    lower_f.startswith(v)
                    or lower_f.split("-")[0] == v.split("-")[0]
                    or v in lower_f.split("-")
                    for v in slug_variants
                ):
                    related.append(f)
            return sorted(list(set(related)))

        # Create products and images
        for title, slug, price, inventory, collection_id in products:
            collection = collection_objs[collection_id - 1]
            product, created = Product.objects.get_or_create(
                title=title,
                slug=slug,
                defaults={
                    "description": "",
                    "unit_price": price,
                    "inventory": inventory,
                    "collection": collection,
                },
            )

            related_images = find_related_images(slug, media_path)

            if not related_images:
                self.stdout.write(f"⚠️  No images found for {title}")
                continue

            # delete existing images before reseeding
            ProductImage.objects.filter(product=product).delete()

            first_image = True
            for img_name in related_images:
                img_path = os.path.join(media_path, img_name)
                if os.path.exists(img_path):
                    with open(img_path, "rb") as f:
                        image_obj = ProductImage.objects.create(
                            product=product,
                            image=File(f, name=img_name),
                        )
                        if first_image:
                            product.featured_image = image_obj.image
                            product.save()
                            first_image = False

            self.stdout.write(
                f"✅ Added product: {title} ({len(related_images)} images)"
            )

        self.stdout.write(self.style.SUCCESS(
            "🎉 Seeding completed successfully!"))
