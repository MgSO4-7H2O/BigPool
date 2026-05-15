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
from bigpool.viewmodels.task_viewmodel import TaskViewModel


class TaskWindow(QDialog):
    def __init__(self, db: Database, on_changed=None, parent=None):
        super().__init__(parent)
        self._vm = TaskViewModel(db)
        self._on_changed = on_changed
        self.setWindowTitle("Todo")

        layout = QVBoxLayout(self)
        self._list = QListWidget()
        layout.addWidget(self._list)

        form = QFormLayout()
        self._title = QLineEdit()
        self._reward = QLineEdit()
        self._desc = QLineEdit()
        form.addRow("标题", self._title)
        form.addRow("奖励金额", self._reward)
        form.addRow("描述(可选)", self._desc)
        layout.addLayout(form)

        btns = QHBoxLayout()
        self._btn_add = QPushButton("新增")
        self._btn_complete = QPushButton("完成选中")
        self._btn_delete = QPushButton("删除选中")
        btns.addWidget(self._btn_add)
        btns.addWidget(self._btn_complete)
        btns.addWidget(self._btn_delete)
        layout.addLayout(btns)

        self._btn_add.clicked.connect(self._add)
        self._btn_complete.clicked.connect(self._complete)
        self._btn_delete.clicked.connect(self._delete)

        self.refresh()

    def refresh(self) -> None:
        self._list.clear()
        for t in self._vm.list_pending_tasks():
            item = QListWidgetItem(f"[{t['id']}] {t['title']}  +{t['reward_amount']}")
            item.setData(256, t["id"])
            self._list.addItem(item)

    def _selected_id(self) -> int | None:
        item = self._list.currentItem()
        return None if item is None else int(item.data(256))

    def _add(self) -> None:
        res = self._vm.create_task(self._title.text(), self._reward.text(), description=self._desc.text() or None)
        if not res["ok"]:
            QMessageBox.warning(self, "新增失败", res["error"] or "未知错误。")
            return
        self._title.clear()
        self._reward.clear()
        self._desc.clear()
        self.refresh()
        if self._on_changed:
            self._on_changed()

    def _complete(self) -> None:
        tid = self._selected_id()
        if tid is None:
            return
        res = self._vm.complete_task(tid)
        if not res["ok"]:
            QMessageBox.warning(self, "完成失败", res["error"] or "未知错误。")
            return
        self.refresh()
        if self._on_changed:
            self._on_changed()

    def _delete(self) -> None:
        tid = self._selected_id()
        if tid is None:
            return
        res = self._vm.delete_task(tid)
        if not res["ok"]:
            QMessageBox.warning(self, "删除失败", res["error"] or "未知错误。")
            return
        self.refresh()
        if self._on_changed:
            self._on_changed()

