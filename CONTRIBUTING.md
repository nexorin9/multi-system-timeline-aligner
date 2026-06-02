# 贡献指南

感谢您对本项目感兴趣！欢迎提交 Issue 和 Pull Request。

## 开发环境搭建

### 1. 克隆项目

```bash
git clone <repository-url>
cd multi-system-timeline-aligner
```

### 2. 创建虚拟环境（推荐）

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows
venv\Scripts\activate
# Linux/macOS
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 安装开发依赖
pip install pytest pytest-cov
```

### 3. 验证安装

```bash
python -m src.main --version
python -m pytest tests/ -v
```

## 代码风格

本项目遵循 **PEP8** 代码风格规范。

### 编辑器配置

推荐使用 VS Code 或 PyCharm，设置：
- 缩进：4 空格
- 行长度：88 字符（Black 默认）
- 使用 `from __future__ import annotations` 避免类型注解循环依赖

### 格式化工具

项目使用以下工具进行代码格式化：

```bash
# 安装格式化工具
pip install black isort

# 格式化代码
black src/ tests/ scripts/

# 排序 import
isort src/ tests/ scripts/
```

### 运行 lint 检查

```bash
pip install flake8
flake8 src/ tests/ scripts/
```

## 测试

### 运行全部测试

```bash
pytest tests/ -v
```

### 运行特定测试文件

```bash
pytest tests/test_models.py -v
```

### 运行带覆盖率测试

```bash
pytest tests/ --cov=src --cov-report=term-missing
```

### 测试数据说明

测试使用 `data/sample/` 目录下的示例 CSV 文件。如需重新生成：

```bash
python scripts/generate_sample_data.py
python scripts/init_db.py
```

## 提交 Pull Request

### 分支命名

- `feature/` - 新功能
- `fix/` - Bug 修复
- `docs/` - 文档更新
- `refactor/` - 代码重构

### 开发流程

1. **Fork** 本仓库到您的 GitHub 账号
2. **Clone** 您的 Fork：
   ```bash
   git clone https://github.com/<your-username>/multi-system-timeline-aligner.git
   ```
3. **创建特性分支**：
   ```bash
   git checkout -b feature/your-feature-name
   ```
4. **进行开发**：编写代码、添加测试、更新文档
5. **提交代码**：
   ```bash
   git add .
   git commit -m "feat: add some feature"
   ```
6. **推送分支**：
   ```bash
   git push origin feature/your-feature-name
   ```
7. **创建 Pull Request**：在 GitHub 上发起 PR，描述您的更改

### Commit 消息规范

推荐使用 [Conventional Commits](https://www.conventionalcommits.org/) 格式：

```
<type>: <subject>

<body>
```

类型（type）：
- `feat`: 新功能
- `fix`: Bug 修复
- `docs`: 文档更新
- `style`: 代码格式（不影响功能）
- `refactor`: 重构
- `test`: 测试相关
- `chore`: 构建/工具变更

示例：

```
feat: add department filter support

支持通过命令行按科室过滤数据，
方便医保办对账时只关注特定科室的数据。

Closes #123
```

## 项目结构说明

```
multi-system-timeline-aligner/
├── src/
│   ├── models/      # 数据模型（HIS医嘱、护理记录、计费记录、统一事件）
│   ├── loaders/     # 数据加载层（CSV、数据库、工厂）
│   ├── engine/      # 核心引擎（时间线构建、矛盾检测）
│   ├── output/      # 输出报告（CLI、HTML、导出）
│   └── utils/       # 工具函数（日志、验证）
├── scripts/         # 辅助脚本（示例数据生成、数据库初始化）
├── data/sample/      # 示例数据
└── tests/           # 单元测试和集成测试
```

## 报告问题

提交 Issue 时，请包含：

- Python 版本
- 操作系统
- 复现步骤
- 期望行为 vs 实际行为
- 相关日志输出

## 获取帮助

如有疑问，可在 GitHub Issues 中提问。