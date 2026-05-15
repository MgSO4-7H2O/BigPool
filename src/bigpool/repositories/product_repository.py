from __future__ import annotations

from bigpool.domain.enums import ProductStatus
from bigpool.domain.models import Product
from bigpool.domain.money import amount_from_db_text, amount_to_db_text
from bigpool.utils.time_utils import now_iso, parse_iso


class ProductRepository:
    def list_active(self, conn) -> list[Product]:
        rows = conn.execute(
            "SELECT * FROM products WHERE status = ? AND deleted_at IS NULL ORDER BY id DESC;",
            (ProductStatus.ACTIVE.value,),
        ).fetchall()
        return [self._row_to_product(r) for r in rows]

    def get(self, conn, product_id: int) -> Product | None:
        row = conn.execute("SELECT * FROM products WHERE id = ?;", (product_id,)).fetchone()
        return None if row is None else self._row_to_product(row)

    def create(self, conn, name: str, price, description: str | None) -> int:
        now = now_iso()
        cur = conn.execute(
            """
            INSERT INTO products(name, price, description, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?);
            """,
            (name, amount_to_db_text(price), description, ProductStatus.ACTIVE.value, now, now),
        )
        return int(cur.lastrowid)

    def set_status(self, conn, product_id: int, status: ProductStatus) -> None:
        conn.execute(
            "UPDATE products SET status = ?, updated_at = ? WHERE id = ?;",
            (status.value, now_iso(), product_id),
        )

    def soft_delete(self, conn, product_id: int) -> None:
        conn.execute(
            """
            UPDATE products SET status = ?, deleted_at = ?, updated_at = ?
            WHERE id = ?;
            """,
            (ProductStatus.DELETED.value, now_iso(), now_iso(), product_id),
        )

    def _row_to_product(self, row) -> Product:
        return Product(
            id=int(row["id"]),
            name=row["name"],
            price=amount_from_db_text(row["price"]),
            description=row["description"],
            status=ProductStatus(row["status"]),
            created_at=parse_iso(row["created_at"]),
            updated_at=parse_iso(row["updated_at"]),
        )

