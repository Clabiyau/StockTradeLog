# 股票交易日志系统

一个用于记录和管理股票选股、交易记录的全栈应用系统。

## 功能特性

- 📝 **选股记录管理**：记录每日选股信息，支持图片上传和评价
- 💰 **交易记录管理**：记录买入/卖出交易，自动计算交易金额
- 📊 **数据分析**：提供选股时间轴和交易聚类分析
- 🖼️ **图片管理**：按日期和股票代码自动组织图片文件
- ✏️ **记录编辑**：支持修改和删除选股、交易记录

## 技术栈

### 前端
- React + TypeScript
- Vite
- date-fns

### 后端
- Python + Flask
- SQLite
- PyYAML

## 项目结构

```
StockTradeLog/
├── backend/              # Python Flask 后端
│   ├── app.py           # Flask 主应用
│   ├── config.py        # 配置管理
│   ├── config.yaml      # 配置文件（需自行创建）
│   ├── database/        # 数据库相关
│   ├── routes/          # API 路由
│   ├── utils/           # 工具函数
│   └── requirements.txt # Python 依赖
├── src/                  # React 前端
│   ├── components/      # React 组件
│   └── utils/           # 工具函数
└── package.json         # Node.js 依赖
```

## 快速开始

### 1. 安装依赖

**前端：**
```bash
npm install
```

**后端：**
```bash
cd backend
pip install -r requirements.txt
```

### 2. 配置

复制配置文件示例：
```bash
cd backend
copy config.yaml.example config.yaml
```

编辑 `backend/config.yaml`，修改以下路径：
- `database.path`: 数据库文件路径
- `storage.image_upload_dir`: 图片存储目录
- `logging.file`: 日志文件路径

### 3. 初始化数据库

```bash
cd backend
python database\init_db.py
```

或使用脚本：
- Windows: `init_db.bat`
- PowerShell: `.\init_db.ps1`

### 4. 运行项目

**启动后端：**
```bash
cd backend
python app.py
```

**启动前端：**
```bash
npm run dev
```

访问 `http://localhost:3000` 查看应用。

## 配置说明

详细配置说明请参考：
- `backend/README_CONFIG.md` - 配置文件说明
- `backend/README_DB.md` - 数据库说明

## 开发

### 前端开发
```bash
npm run dev      # 开发服务器
npm run build    # 构建生产版本
npm run preview  # 预览构建结果
```

### 后端开发
```bash
cd backend
python app.py    # 启动开发服务器（默认端口 5000）
```

## 许可证

MIT License
