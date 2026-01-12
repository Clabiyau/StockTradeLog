# 股票交易日志系统 - 后端API

基于Flask的RESTful API后端服务

## 项目结构

```
backend/
├── app.py                 # Flask主应用
├── requirements.txt       # Python依赖
├── .env.example          # 环境变量示例
├── routes/               # API路由
│   ├── __init__.py
│   ├── stock_routes.py   # 选股记录路由
│   └── trade_routes.py   # 交易记录路由
├── models/               # 数据模型
│   ├── __init__.py
│   ├── stock_model.py    # 选股记录模型
│   └── trade_model.py    # 交易记录模型
└── utils/                # 工具函数
    ├── __init__.py
    └── storage.py        # 数据存储工具
```

## 安装和运行

### 1. 安装依赖

```bash
cd backend
pip install -r requirements.txt
```

### 2. 配置应用

#### 方式一：使用YAML配置文件（推荐）

```bash
cp config.yaml.example config.yaml
# 编辑 config.yaml 文件，根据需要修改配置
```

主要配置项：
- `database.path`: 数据库文件路径
- `app.host`: 服务器地址
- `app.port`: 服务器端口
- `app.secret_key`: 应用密钥（生产环境请修改）
- `storage.image_upload_dir`: 图片上传目录

#### 方式二：使用环境变量

也可以通过环境变量覆盖配置：
```bash
export DB_PATH=data/sqlite3/stock_trade_log.db
export FLASK_PORT=5000
export SECRET_KEY=your-secret-key
```

### 3. 初始化数据库

**方式一：使用启动脚本（推荐）**
```bash
# Windows批处理文件
init_db.bat

# 或PowerShell脚本
.\init_db.ps1
```

**方式二：从backend目录运行**
```bash
cd backend
python database\init_db.py
```

**方式三：使用模块方式运行**
```bash
# 从项目根目录
python -m backend.database.init_db
```

### 4. 运行开发服务器

```bash
python app.py
```

服务器将在 `http://localhost:5000` 启动

## API端点

### 健康检查
- `GET /api/health` - 检查API服务状态

### 选股记录
- `GET /api/stocks` - 获取选股记录列表
- `GET /api/stocks/<id>` - 获取单个选股记录
- `POST /api/stocks` - 创建选股记录
- `PUT /api/stocks/<id>` - 更新选股记录
- `DELETE /api/stocks/<id>` - 删除选股记录
- `GET /api/stocks/statistics` - 获取选股统计信息

### 交易记录
- `GET /api/trades` - 获取交易记录列表
- `GET /api/trades/<id>` - 获取单个交易记录
- `POST /api/trades` - 创建交易记录
- `PUT /api/trades/<id>` - 更新交易记录
- `DELETE /api/trades/<id>` - 删除交易记录
- `GET /api/trades/statistics` - 获取交易统计信息
- `GET /api/trades/analysis` - 获取交易分析数据

## 开发说明

所有API端点的具体实现逻辑都用 `TODO` 注释标记，需要根据实际需求实现：

1. **数据持久化**：目前使用文件存储（JSON），可以后续改为数据库
2. **数据验证**：需要实现完整的数据验证逻辑
3. **图片处理**：需要实现图片的保存和管理
4. **错误处理**：需要添加完善的错误处理机制
5. **认证授权**：如果需要，可以添加用户认证功能

## 注意事项

- 所有TODO标记的地方都需要实现具体逻辑
- 建议先实现数据模型和存储工具，再实现API路由
- 开发时注意数据格式与前端保持一致
