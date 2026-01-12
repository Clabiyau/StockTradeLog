"""
配置管理模块
从YAML文件加载配置
"""
import yaml
import os
from pathlib import Path
from typing import Dict, Any

# 配置文件路径
CONFIG_FILE = Path(__file__).parent / 'config.yaml'
ENV_FILE = Path(__file__).parent / '.env'


class Config:
    """配置类"""
    
    def __init__(self, config_file: str = None):
        """
        初始化配置
        config_file: 配置文件路径，如果为None则使用默认路径
        """
        self.config_file = config_file or str(CONFIG_FILE)
        self._config = self._load_config()
        self._load_env_overrides()
    
    def _load_config(self) -> Dict[str, Any]:
        """从YAML文件加载配置"""
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
                if config is None:
                    config = {}
                return config
        except FileNotFoundError:
            print(f"警告: 配置文件 {self.config_file} 不存在，使用默认配置")
            return self._get_default_config()
        except Exception as e:
            print(f"警告: 加载配置文件失败: {e}，使用默认配置")
            return self._get_default_config()
    
    def _load_env_overrides(self):
        """从环境变量加载配置覆盖（优先级高于配置文件）"""
        # 数据库路径
        if os.getenv('DB_PATH'):
            self._config.setdefault('database', {})['path'] = os.getenv('DB_PATH')
        
        # Flask配置
        if os.getenv('FLASK_HOST'):
            self._config.setdefault('app', {})['host'] = os.getenv('FLASK_HOST')
        if os.getenv('FLASK_PORT'):
            self._config.setdefault('app', {})['port'] = int(os.getenv('FLASK_PORT'))
        if os.getenv('FLASK_DEBUG'):
            self._config.setdefault('app', {})['debug'] = os.getenv('FLASK_DEBUG').lower() == 'true'
        if os.getenv('SECRET_KEY'):
            self._config.setdefault('app', {})['secret_key'] = os.getenv('SECRET_KEY')
    
    def _get_default_config(self) -> Dict[str, Any]:
        """获取默认配置"""
        return {
            'database': {
                'type': 'sqlite3',
                'path': 'D:/Data/stock_data/stock_project/sqlite3/stock_trade_log.db',
                'auto_init': True
            },
            'app': {
                'host': '0.0.0.0',
                'port': 5000,
                'debug': True,
                'secret_key': 'dev-secret-key-change-in-production'
            },
            'cors': {
                'enabled': True,
                'origins': '*'
            },
            'storage': {
                'image_upload_dir': 'D:/Data/stock_data/stock_project/images',
                'allowed_image_formats': ['jpg', 'jpeg', 'png', 'gif', 'webp'],
                'max_image_size_mb': 10
            },
            'logging': {
                'level': 'INFO',
                'file': 'D:/Data/stock_data/stock_project/log/app.log',
                'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            }
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置值
        key: 配置键，支持点号分隔的嵌套键，如 'database.path'
        default: 默认值
        """
        keys = key.split('.')
        value = self._config
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        return value
    
    def get_database_path(self) -> str:
        """获取数据库文件路径（绝对路径）"""
        db_path = self.get('database.path', 'D:/Data/stock_data/stock_project/sqlite3/stock_trade_log.db')
        # 如果是相对路径，转换为绝对路径（相对于backend目录）
        if not os.path.isabs(db_path):
            backend_dir = Path(__file__).parent
            db_path = str(backend_dir / db_path)
        return db_path
    
    def get_image_upload_dir(self) -> str:
        """获取图片上传目录（绝对路径）"""
        upload_dir = self.get('storage.image_upload_dir', 'D:/Data/stock_data/stock_project/images')
        # 如果是相对路径，转换为绝对路径
        if not os.path.isabs(upload_dir):
            backend_dir = Path(__file__).parent
            upload_dir = str(backend_dir / upload_dir)
        return upload_dir
    
    @property
    def database(self) -> Dict[str, Any]:
        """获取数据库配置"""
        return self.get('database', {})
    
    @property
    def app(self) -> Dict[str, Any]:
        """获取应用配置"""
        return self.get('app', {})
    
    @property
    def cors(self) -> Dict[str, Any]:
        """获取CORS配置"""
        return self.get('cors', {})
    
    @property
    def storage(self) -> Dict[str, Any]:
        """获取存储配置"""
        return self.get('storage', {})
    
    @property
    def logging(self) -> Dict[str, Any]:
        """获取日志配置"""
        return self.get('logging', {})


# 创建全局配置实例
config = Config()
