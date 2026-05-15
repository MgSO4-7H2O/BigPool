# BigPool（大水池）

BigPool 是一个轻量级、本地运行、不联网、无服务器、无账号系统、不支持多设备同步的 Windows 桌面自律消费工具。它以“水位/水位上限/冰砖/西瓜”的形式帮助你管理心理可支配余额，并将真实消费通过“商城购买商品”记录在本地 SQLite 中。

## 功能（第一版）

- 主窗口（无边框、透明背景、可拖动）：展示当前水位 / 水位上限 / 冰砖 / 西瓜 / 水位百分比
- Todo：新增任务、查看待办、完成任务、删除任务（软删除）
- 商城：新增商品、查看可购买商品、购买商品、删除商品（软删除）
- 冰箱：使用冰砖、使用西瓜、添加西瓜来源（可填备注）
- 设置：设置初始水位上限、查看数据库路径、是否尝试置于底层、保存设置
- 月初结算：检测到新月份时弹出预览，确认后执行结算；未确认前禁止核心状态修改

## 环境配置

- Python 3.11+
- Windows 10/11

安装依赖：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## 如何运行

开发运行：

```powershell
# 方案 A：临时设置 PYTHONPATH（推荐，和 scripts/run_dev.ps1 一致）
$env:PYTHONPATH=".\src"
python -m bigpool
```

或：

```powershell
.\scripts\run_dev.ps1
```

也可以安装为可编辑模式后运行：

```powershell
pip install -e .
python -m bigpool
```

## 如何打包（PyInstaller）

```powershell
.\scripts\build_exe.ps1
```

输出：

- `dist/BigPool/BigPool.exe`

## 软件规则（摘要）

- 金额默认单位为元，所有金额必须保留两位小数，业务逻辑使用 `Decimal`，禁止使用 `float`
- 当前水位不能手动增加；只能通过完成任务或使用冰砖增加
- 真实消费必须通过商城“购买商品”记录
- 手动减少水位只减少 `current_water`，不减少 `current_capacity`，用于少数心理调整
- 月初结算未确认前，禁止完成任务/购买商品/使用冰砖/使用西瓜/添加西瓜/手动减少水位/修改初始水位上限

## 项目结构

```
src/bigpool/
  domain/        业务实体、枚举、异常、金额工具
  repositories/  SQLite 初始化、迁移、读写与事务
  services/      核心业务规则（状态变更都在这里）
  viewmodels/    View 与 Service 的桥梁（解析金额文本、捕获业务异常）
  views/         PySide6 UI（只负责展示与事件收集）
  utils/         路径、时间、校验等工具
assets/          预留美术资源目录
data/            开发阶段数据库 fallback 目录
scripts/         开发运行与打包脚本
```

## 数据存储位置

- Windows 默认：`%APPDATA%\BigPool\big_pool.db`
- 开发 fallback：`data/big_pool_dev.db`

路径集中在 `src/bigpool/utils/paths.py`，避免硬编码。

## 后续可扩展方向

- 统计图表、成就系统、更多资源类型（皮肤/动画）、更丰富的桌宠表现
- 更细致的日志回放、导出/备份（本地文件）
- 更丰富的 UI 主题与 QSS 动效

## 金额规则

- 所有金额默认单位为元，保留两位小数
- UI 输入支持：`12` / `12.5` / `12.50`
- 小数位超过两位（如 `12.345`）视为非法输入，不自动四舍五入
