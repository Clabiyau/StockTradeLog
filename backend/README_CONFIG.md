# 配置文件说明

## 配置文件位置

- `config.yaml` - 实际使用的配置文件（已加入.gitignore，不会提交到版本控制）
- `config.yaml.example` - 配置文件示例（可以提交到版本控制）

## 首次使用

1. 复制示例配置文件：
```bash
cp config.yaml.example config.yaml
```

2. 根据需要修改 `config.yaml` 中的配置项

## 配置项说明

### 数据库配置 (database)

```yaml
database:
  type: sqlite3                    # 数据库类型
  path: data/sqlite3/stock_trade_log.db  # 数据库文件路径（相对于backend目录）
  auto_init: true                  # 是否自动初始化数据库
```

### Flask应用配置 (app)

```yaml
app:
  host: 0.0.0.0                   # 服务器监听地址
  port: 5000                       # 服务器端口
  debug: true                      # 是否开启调试模式（生产环境应设为false）
  secret_key: your-secret-key      # 应用密钥（生产环境必须修改）
```

### CORS配置 (cors)

```yaml
cors:
  enabled: true                    # 是否启用CORS
  origins: "*"                     # 允许的源（*表示允许所有，生产环境建议指定具体域名）
```

### 文件存储配置 (storage)

```yaml
storage:
  image_upload_dir: data/uploads/images  # 图片上传目录（相对于backend目录）
  allowed_image_formats:                 # 允许的图片格式
    - jpg
    - jpeg
    - png
    - gif
    - webp
  max_image_size_mb: 10                  # 最大图片大小（MB）
```

### 日志配置 (logging)

```yaml
logging:
  level: INFO                      # 日志级别: DEBUG, INFO, WARNING, ERROR, CRITICAL
  file: data/logs/app.log          # 日志文件路径（相对于backend目录，null表示不保存到文件）
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"  # 日志格式
```

## 环境变量覆盖

配置系统支持通过环境变量覆盖配置文件中的值，优先级：环境变量 > 配置文件 > 默认值

支持的环境变量：
- `DB_PATH` - 数据库路径
- `FLASK_HOST` - Flask服务器地址
- `FLASK_PORT` - Flask服务器端口
- `FLASK_DEBUG` - Flask调试模式（true/false）
- `SECRET_KEY` - 应用密钥

示例：
```bash
export DB_PATH=/custom/path/database.db
export FLASK_PORT=8080
python app.py
```

## 在代码中使用配置

```python
from config import config

# 获取配置值
db_path = config.get_database_path()
upload_dir = config.get_image_upload_dir()
secret_key = config.get('app.secret_key')

# 或者使用属性访问
database_config = config.database
app_config = config.app
```

## 注意事项

1. **生产环境**：务必修改 `app.secret_key`，不要使用默认值
2. **路径配置**：可以使用相对路径（相对于backend目录）或绝对路径
3. **配置文件安全**：`config.yaml` 已加入 `.gitignore`，不会提交到版本控制
4. **配置验证**：如果配置文件不存在或格式错误，系统会使用默认配置并输出警告
