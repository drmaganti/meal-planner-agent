"""Loads and queries the product catalog."""

import csv
import os
from dataclasses import dataclass

CATALOG_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "catalog.csv")


@dataclass
class Product:
    product_id: int
    product_name: str
    aisle: str
    department: str
    price: float
    unit: str
    shelf_life: str


def load_catalog(path: str = CATALOG_PATH) -> list[Product]:
    products = []
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            products.append(Product(
                product_id=int(row["product_id"]),
                product_name=row["product_name"],
                aisle=row["aisle"],
                department=row["department"],
                price=float(row["price"]),
                unit=row["unit"],
                shelf_life=row["shelf_life"],
            ))
    return products


def catalog_as_text(products: list[Product]) -> str:
    """Compact text representation for the LLM prompt context."""
    lines = []
    for p in products:
        lines.append(
            f"id={p.product_id} | {p.product_name} | dept={p.department} | "
            f"aisle={p.aisle} | ${p.price:.2f}/{p.unit}"
        )
    return "\n".join(lines)
