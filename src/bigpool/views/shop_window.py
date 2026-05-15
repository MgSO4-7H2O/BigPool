from __future__ import annotations

from PySide6.QtWidgets import (
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from bigpool.repositories.database import Database
from bigpool.viewmodels.shop_viewmodel import ShopViewModel


class ShopWindow(QDialog):
    def __init__(self, db: Database, on_changed=None, parent=None):
        super().__init__(parent)
        self._vm = ShopViewModel(db)
        self._on_changed = on_changed
        self.setWindowTitle("商城")

        layout = QVBoxLayout(self)
        self._list = QListWidget()
        layout.addWidget(self._list)

        form = QFormLayout()
        self._name = QLineEdit()
        self._price = QLineEdit()
        self._desc = QLineEdit()
        form.addRow("名称", self._name)
        form.addRow("价格", self._price)
        form.addRow("描述(可选)", self._desc)
        layout.addLayout(form)

        btns = QHBoxLayout()
        self._btn_add = QPushButton("新增商品")
        self._btn_buy = QPushButton("购买选中")
        self._btn_delete = QPushButton("删除选中")
        btns.addWidget(self._btn_add)
        btns.addWidget(self._btn_buy)
        btns.addWidget(self._btn_delete)
        layout.addLayout(btns)

        self._btn_add.clicked.connect(self._add)
        self._btn_buy.clicked.connect(self._buy)
        self._btn_delete.clicked.connect(self._delete)

        self.refresh()

    def refresh(self) -> None:
        self._list.clear()
        for p in self._vm.list_active_products():
            item = QListWidgetItem(f"[{p['id']}] {p['name']}  -{p['price']}")
            item.setData(256, p["id"])
            self._list.addItem(item)

    def _selected_id(self) -> int | None:
        item = self._list.currentItem()
        return None if item is None else int(item.data(256))

    def _add(self) -> None:
        res = self._vm.create_product(self._name.text(), self._price.text(), description=self._desc.text() or None)
        if not res["ok"]:
            QMessageBox.warning(self, "新增失败", res["error"] or "未知错误。")
            return
        self._name.clear()
        self._price.clear()
        self._desc.clear()
        self.refresh()

    def _buy(self) -> None:
        pid = self._selected_id()
        if pid is None:
            return
        res = self._vm.buy_product(pid)
        if not res["ok"]:
            QMessageBox.warning(self, "购买失败", res["error"] or "未知错误。")
            return
        self.refresh()
        if self._on_changed:
            self._on_changed()

    def _delete(self) -> None:
        pid = self._selected_id()
        if pid is None:
            return
        res = self._vm.delete_product(pid)
        if not res["ok"]:
            QMessageBox.warning(self, "删除失败", res["error"] or "未知错误。")
            return
        self.refresh()

