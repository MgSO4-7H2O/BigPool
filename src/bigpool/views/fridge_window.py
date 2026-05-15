from __future__ import annotations

from PySide6.QtWidgets import (
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
)

from bigpool.repositories.database import Database
from bigpool.viewmodels.fridge_viewmodel import FridgeViewModel


class FridgeWindow(QDialog):
    def __init__(self, db: Database, on_changed=None, parent=None):
        super().__init__(parent)
        self._vm = FridgeViewModel(db)
        self._on_changed = on_changed
        self.setWindowTitle("冰箱")

        layout = QVBoxLayout(self)
        self._lbl = QLabel("-")
        layout.addWidget(self._lbl)

        self._ice_amount = QLineEdit()
        self._melon_amount = QLineEdit()
        self._add_melon_amount = QLineEdit()
        self._add_melon_source = QLineEdit()
        self._add_melon_note = QLineEdit()

        form = QFormLayout()
        form.addRow("使用冰砖金额", self._ice_amount)
        form.addRow("使用西瓜金额", self._melon_amount)
        form.addRow("添加西瓜金额", self._add_melon_amount)
        form.addRow("来源(必填)", self._add_melon_source)
        form.addRow("备注(可选)", self._add_melon_note)
        layout.addLayout(form)

        btns = QHBoxLayout()
        self._btn_use_ice = QPushButton("使用冰砖")
        self._btn_use_melon = QPushButton("使用西瓜")
        self._btn_add_melon = QPushButton("添加西瓜")
        btns.addWidget(self._btn_use_ice)
        btns.addWidget(self._btn_use_melon)
        btns.addWidget(self._btn_add_melon)
        layout.addLayout(btns)

        self._btn_use_ice.clicked.connect(self._use_ice)
        self._btn_use_melon.clicked.connect(self._use_melon)
        self._btn_add_melon.clicked.connect(self._add_melon)

        self.refresh()

    def refresh(self) -> None:
        d = self._vm.get_fridge_data()
        self._lbl.setText(
            f"水位 {d['current_water']} / 上限 {d['current_capacity']}    冰砖 {d['ice_blocks']}    西瓜 {d['watermelons']}"
        )

    def _use_ice(self) -> None:
        res = self._vm.use_ice(self._ice_amount.text())
        if not res["ok"]:
            QMessageBox.warning(self, "操作失败", res["error"] or "未知错误。")
            return
        self._ice_amount.clear()
        self.refresh()
        if self._on_changed:
            self._on_changed()

    def _use_melon(self) -> None:
        res = self._vm.use_watermelon(self._melon_amount.text())
        if not res["ok"]:
            QMessageBox.warning(self, "操作失败", res["error"] or "未知错误。")
            return
        self._melon_amount.clear()
        self.refresh()
        if self._on_changed:
            self._on_changed()

    def _add_melon(self) -> None:
        res = self._vm.add_watermelon(
            self._add_melon_amount.text(),
            self._add_melon_source.text(),
            note=self._add_melon_note.text() or None,
        )
        if not res["ok"]:
            QMessageBox.warning(self, "操作失败", res["error"] or "未知错误。")
            return
        self._add_melon_amount.clear()
        self._add_melon_source.clear()
        self._add_melon_note.clear()
        self.refresh()
        if self._on_changed:
            self._on_changed()

