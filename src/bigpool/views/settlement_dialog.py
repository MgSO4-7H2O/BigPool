from __future__ import annotations

from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QMessageBox, QPushButton, QVBoxLayout

from bigpool.viewmodels.main_viewmodel import MainViewModel


class SettlementDialog(QDialog):
    def __init__(self, vm: MainViewModel, parent=None):
        super().__init__(parent)
        self._vm = vm
        self.setWindowTitle("月初结算确认")
        self.setModal(True)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("检测到新月份，需要先确认月初结算。"))

        p = self._vm.get_settlement_preview()
        layout.addWidget(QLabel(f"冰砖将增加水位：{p['will_add_to_water_from_ice']}"))
        layout.addWidget(QLabel(f"西瓜将增加上限：{p['will_add_to_capacity_from_melon']}"))
        layout.addWidget(QLabel(f"当前水位将重置为：{p['current_water_reset_to']}"))
        layout.addWidget(QLabel(f"当前上限将重置为：{p['current_capacity_reset_to']}"))

        btns = QHBoxLayout()
        self._btn_confirm = QPushButton("确认结算")
        self._btn_cancel = QPushButton("稍后")
        btns.addWidget(self._btn_confirm)
        btns.addWidget(self._btn_cancel)
        layout.addLayout(btns)

        self._btn_confirm.clicked.connect(self._confirm)
        self._btn_cancel.clicked.connect(self.reject)

    def _confirm(self) -> None:
        res = self._vm.confirm_monthly_settlement()
        if res["ok"]:
            self.accept()
        else:
            QMessageBox.warning(self, "结算失败", res["error"] or "未知错误。")

