"""
股票交易日志系统 - Flask后端主应用
"""
from flask import Flask
from flask_cors import CORS
from config import config


# 创建Flask应用
app = Flask(__name__)

# 从配置文件加载应用配置
app_config = config.app
app.config['SECRET_KEY'] = app_config.get('secret_key', 'dev-secret-key-change-in-production')
app.config['JSON_AS_ASCII'] = False  # 支持中文JSON响应

# 配置CORS
cors_config = config.cors
if cors_config.get('enabled', True):
    CORS(app, origins=cors_config.get('origins', '*'))

# 初始化数据库（确保表结构存在）
from database.db import Database
db = Database()

# 注册蓝图
from routes import stock_routes, trade_routes

app.register_blueprint(stock_routes.bp, url_prefix='/api/stocks')
app.register_blueprint(trade_routes.bp, url_prefix='/api/trades')


@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return {'status': 'ok', 'message': '股票交易日志系统API运行正常'}, 200


if __name__ == '__main__':
    # 从配置文件读取服务器配置
    app.run(
        host=app_config.get('host', '0.0.0.0'),
        port=app_config.get('port', 5000),
        debug=app_config.get('debug', True)
    )
