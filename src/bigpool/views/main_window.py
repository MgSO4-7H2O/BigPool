from __future__ import annotations

from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QFrame, QGridLayout, QLabel, QMenu, QPushButton, QHBoxLayout, QVBoxLayout, QWidget

from bigpool.config import DEFAULT_WINDOW_POS
from bigpool.repositories.database import Database
from bigpool.viewmodels.main_viewmodel import MainViewModel
from bigpool.views.fridge_window import FridgeWindow
from bigpool.views.settings_dialog import SettingsDialog
from bigpool.views.settlement_dialog import SettlementDialog
from bigpool.views.shop_window import ShopWindow
from bigpool.views.task_window import TaskWindow


class MainWindow(QWidget):
    def __init__(self, db: Database):
        super().__init__()
        self._db = db
        self._vm = MainViewModel(db)
        self._drag_pos: QPoint | None = None

        self.setWindowTitle("BigPool")
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground, True)

        self._build_ui()
        self._restore_window_position()
        self._apply_keep_bottom_setting()
        self.refresh_ui()
        self._maybe_show_settlement()

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(6, 6, 6, 6)

        card = QFrame()
        card.setObjectName("card")
        card.setStyleSheet(
            "#card{background:rgba(20,20,20,160); border:1px solid rgba(255,255,255,40); border-radius:10px;}"
        )
        outer.addWidget(card)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(10, 10, 10, 10)

        grid = QGridLayout()
        self._lbl_water = QLabel("-")
        self._lbl_cap = QLabel("-")
        self._lbl_ice = QLabel("-")
        self._lbl_melon = QLabel("-")
        self._lbl_pct = QLabel("-")

        grid.addWidget(QLabel("水位"), 0, 0)
        grid.addWidget(self._lbl_water, 0, 1)
        grid.addWidget(QLabel("上限"), 1, 0)
        grid.addWidget(self._lbl_cap, 1, 1)
        grid.addWidget(QLabel("冰砖"), 2, 0)
        grid.addWidget(self._lbl_ice, 2, 1)
        grid.addWidget(QLabel("西瓜"), 3, 0)
        grid.addWidget(self._lbl_melon, 3, 1)
        grid.addWidget(QLabel("百分比"), 4, 0)
        grid.addWidget(self._lbl_pct, 4, 1)
        layout.addLayout(grid)

        btn_row = QHBoxLayout()
        self._btn_todo = QPushButton("Todo")
        self._btn_shop = QPushButton("商城")
        self._btn_fridge = QPushButton("冰箱")
        self._btn_settings = QPushButton("设置")
        self._btn_save = QPushButton("保存")
        self._btn_exit = QPushButton("退出")
        for b in [
            self._btn_todo,
            self._btn_shop,
            self._btn_fridge,
            self._btn_settings,
            self._btn_save,
            self._btn_exit,
        ]:
            btn_row.addWidget(b)
        layout.addLayout(btn_row)

        self._btn_todo.clicked.connect(self._open_todo)
        self._btn_shop.clicked.connect(self._open_shop)
        self._btn_fridge.clicked.connect(self._open_fridge)
        self._btn_settings.clicked.connect(self._open_settings)
        self._btn_save.clicked.connect(self._save_position)
        self._btn_exit.clicked.connect(self.close)

    def refresh_ui(self) -> None:
        data = self._vm.get_dashboard_data()
        self._lbl_water.setText(data["current_water"])
        self._lbl_cap.setText(data["current_capacity"])
        self._lbl_ice.setText(data["ice_blocks"])
        self._lbl_melon.setText(data["watermelons"])
        self._lbl_pct.setText(data["water_percent"])

        if data["pending_settlement"]:
            self.setToolTip(
                f"待结算：上次结算 {data['last_settlement_month']}，当前 {data['current_month']}。请先确认月初结算。"
            )
        else:
            self.setToolTip("")

    def _maybe_show_settlement(self) -> None:
        if not self._vm.is_pending_settlement():
            return
        dlg = SettlementDialog(self._vm, self)
        dlg.exec()
        self.refresh_ui()

    def _open_todo(self) -> None:
        TaskWindow(self._db, on_changed=self.refresh_ui, parent=self).show()

    def _open_shop(self) -> None:
        ShopWindow(self._db, on_changed=self.refresh_ui, parent=self).show()

    def _open_fridge(self) -> None:
        FridgeWindow(self._db, on_changed=self.refresh_ui, parent=self).show()

    def _open_settings(self) -> None:
        dlg = SettingsDialog(self._db, parent=self)
        dlg.exec()
        self._apply_keep_bottom_setting()
        self.refresh_ui()

    def _save_position(self) -> None:
        self._vm.save_window_position(self.x(), self.y())

    def _restore_window_position(self) -> None:
        pos = self._vm.get_window_position()
        if pos is None:
            self.move(*DEFAULT_WINDOW_POS)
        else:
            self.move(*pos)

    def _apply_keep_bottom_setting(self) -> None:
        from bigpool.repositories.app_state_repository import AppStateRepository

        repo = AppStateRepository()
        with self._db.read_only() as conn:
            keep_bottom = repo.get_setting(conn, "keep_bottom") or "0"
        want = keep_bottom == "1"
        self.setWindowFlag(Qt.WindowStaysOnBottomHint, want)
        self.show()

    def contextMenuEvent(self, event) -> None:
        menu = QMenu(self)
        menu.addAction(QAction("Todo", self, triggered=self._open_todo))
        menu.addAction(QAction("商城", self, triggered=self._open_shop))
        menu.addAction(QAction("冰箱", self, triggered=self._open_fridge))
        menu.addAction(QAction("设置", self, triggered=self._open_settings))
        menu.addSeparator()
        menu.addAction(QAction("保存", self, triggered=self._save_position))
        menu.addAction(QAction("退出", self, triggered=self.close))
        menu.exec(event.globalPos())

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event) -> None:
        if event.buttons() & Qt.LeftButton and self._drag_pos is not None:
            self.move(event.globalPosition().toPoint() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event) -> None:
        if event.button() == Qt.LeftButton:
            self._drag_pos = None
            event.accept()

    def closeEvent(self, event) -> None:
        self._save_position()
        super().closeEvent(event)

