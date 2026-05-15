from __future__ import annotations

from PySide6.QtWidgets import (
    QCheckBox,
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
from bigpool.viewmodels.settings_viewmodel import SettingsViewModel


class SettingsDialog(QDialog):
    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self._vm = SettingsViewModel(db)
        self.setWindowTitle("设置")
        self.setModal(True)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        self._initial_capacity = QLineEdit()
        self._db_path = QLabel(self._vm.get_database_path())
        self._keep_bottom = QCheckBox("尝试置于底层（不保证所有系统有效）")

        s = self._vm.get_settings()
        self._keep_bottom.setChecked((s.get("keep_bottom") or "0") == "1")

        form.addRow("初始水位上限", self._initial_capacity)
        form.addRow("数据库路径", self._db_path)
        form.addRow("", self._keep_bottom)
        layout.addLayout(form)

        hint = QLabel("提示：手动减少水位只会调整心理可支配余额；补记真实消费请前往商城购买商品。")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        reduce_form = QFormLayout()
        self._reduce_amount = QLineEdit()
        self._reduce_reason = QLineEdit()
        reduce_form.addRow("手动减少水位金额", self._reduce_amount)
        reduce_form.addRow("原因(必填)", self._reduce_reason)
        layout.addLayout(reduce_form)

        btns = QHBoxLayout()
        self._btn_save = QPushButton("保存设置")
        self._btn_reduce = QPushButton("执行减少")
        self._btn_close = QPushButton("关闭")
        btns.addWidget(self._btn_save)
        btns.addWidget(self._btn_reduce)
        btns.addWidget(self._btn_close)
        layout.addLayout(btns)

        self._btn_save.clicked.connect(self._save)
        self._btn_reduce.clicked.connect(self._reduce)
        self._btn_close.clicked.connect(self.accept)

    def _save(self) -> None:
        if self._initial_capacity.text().strip():
            res = self._vm.update_initial_capacity(self._initial_capacity.text())
            if not res["ok"]:
                QMessageBox.warning(self, "保存失败", res["error"] or "未知错误。")
                return

        keep_bottom = "1" if self._keep_bottom.isChecked() else "0"
        res = self._vm.save_setting("keep_bottom", keep_bottom)
        if not res["ok"]:
            QMessageBox.warning(self, "保存失败", res["error"] or "未知错误。")
            return

        QMessageBox.information(self, "已保存", "设置已保存。")

    def _reduce(self) -> None:
        res = self._vm.manual_reduce_water(self._reduce_amount.text(), self._reduce_reason.text())
        if not res["ok"]:
            QMessageBox.warning(self, "操作失败", res["error"] or "未知错误。")
            return
        self._reduce_amount.clear()
        self._reduce_reason.clear()
        QMessageBox.information(self, "已完成", "已手动减少水位。")
