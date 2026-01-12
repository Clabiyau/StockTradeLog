"""
数据库连接和操作类
"""
import sqlite3
import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from contextlib import contextmanager
from config import config


class Database:
    """数据库操作类"""
    
    def __init__(self, db_path: str = None, auto_init: bool = None):
        """初始化数据库连接"""
        if db_path is None:
            self.db_path = config.get_database_path()
        else:
            self.db_path = db_path
        self._ensure_db_dir()
        
        if auto_init is None:
            auto_init = config.get('database.auto_init', True)
        
        if auto_init:
            self._init_database()
    
    def _ensure_db_dir(self):
        """确保数据库目录存在"""
        db_path_obj = Path(self.db_path)
        db_path_obj.parent.mkdir(parents=True, exist_ok=True)
    
    @contextmanager
    def get_connection(self):
        """获取数据库连接的上下文管理器"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def _init_database(self):
        """初始化数据库，创建表结构"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS stocks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date DATE NOT NULL,
                    code TEXT NOT NULL,
                    name TEXT NOT NULL,
                    comment TEXT DEFAULT '',
                    images TEXT DEFAULT '[]',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS trades (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date DATE NOT NULL,
                    code TEXT NOT NULL,
                    name TEXT NOT NULL,
                    type TEXT NOT NULL CHECK(type IN ('buy', 'sell')),
                    price REAL NOT NULL CHECK(price > 0),
                    trade_quantity INTEGER NOT NULL CHECK(trade_quantity > 0),
                    quantity INTEGER NOT NULL CHECK(quantity >= 0),
                    amount REAL NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS trade_evaluations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    trade_id INTEGER NOT NULL,
                    thinking TEXT DEFAULT '',
                    reflection TEXT DEFAULT '',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (trade_id) REFERENCES trades(id) ON DELETE CASCADE
                )
            ''')
            
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_stocks_date ON stocks(date)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_stocks_code ON stocks(code)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_trades_date ON trades(date)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_trades_type ON trades(type)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_trades_code ON trades(code)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_trade_evaluations_trade_id ON trade_evaluations(trade_id)')
            
            conn.commit()
    
    def create_stock(self, stock_data: Dict[str, Any]) -> Optional[int]:
        """创建选股记录，返回自增ID"""
        try:
            # 验证必填字段
            if 'date' not in stock_data or not stock_data['date']:
                print(f"[ERROR] 创建选股记录失败: date字段缺失或为空")
                print(f"[DEBUG] 接收到的数据: {stock_data}")
                return None
            if 'code' not in stock_data or not stock_data['code']:
                print(f"[ERROR] 创建选股记录失败: code字段缺失或为空")
                print(f"[DEBUG] 接收到的数据: {stock_data}")
                return None
            if 'name' not in stock_data or not stock_data['name']:
                print(f"[ERROR] 创建选股记录失败: name字段缺失或为空")
                print(f"[DEBUG] 接收到的数据: {stock_data}")
                return None
            
            images_json = json.dumps(stock_data.get('images', []))
            print(f"[DEBUG] 准备插入数据: date={stock_data['date']}, code={stock_data['code']}, name={stock_data['name']}")
            
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO stocks (date, code, name, comment, images)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    stock_data['date'],
                    stock_data['code'],
                    stock_data['name'],
                    stock_data.get('comment', ''),
                    images_json
                ))
                stock_id = cursor.lastrowid
                print(f"[SUCCESS] 创建选股记录成功，ID: {stock_id}")
                return stock_id
        except sqlite3.IntegrityError as e:
            print(f"[ERROR] 创建选股记录失败（数据库约束错误）: {e}")
            import traceback
            traceback.print_exc()
            return None
        except Exception as e:
            print(f"[ERROR] 创建选股记录失败: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def get_stock(self, stock_id: int) -> Optional[Dict[str, Any]]:
        """获取单个选股记录"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM stocks WHERE id = ?', (stock_id,))
            row = cursor.fetchone()
            if row:
                return self._row_to_dict(row, ['images'])
            return None
    
    def get_stocks(self, 
                   date: Optional[str] = None,
                   start_date: Optional[str] = None,
                   end_date: Optional[str] = None,
                   code: Optional[str] = None) -> List[Dict[str, Any]]:
        """获取选股记录列表，支持按日期、日期范围、股票代码筛选"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = 'SELECT * FROM stocks WHERE 1=1'
            params = []
            
            if date:
                query += ' AND date = ?'
                params.append(date)
            elif start_date and end_date:
                query += ' AND date BETWEEN ? AND ?'
                params.extend([start_date, end_date])
            elif start_date:
                query += ' AND date >= ?'
                params.append(start_date)
            elif end_date:
                query += ' AND date <= ?'
                params.append(end_date)
            
            if code:
                query += ' AND code = ?'
                params.append(code)
            
            query += ' ORDER BY date DESC, created_at DESC'
            cursor.execute(query, params)
            rows = cursor.fetchall()
            return [self._row_to_dict(row, ['images']) for row in rows]
    
    def update_stock(self, stock_id: int, stock_data: Dict[str, Any]) -> bool:
        """更新选股记录"""
        try:
            images_json = json.dumps(stock_data.get('images', []))
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE stocks 
                    SET date = ?, code = ?, name = ?, comment = ?, images = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (
                    stock_data.get('date'),
                    stock_data.get('code'),
                    stock_data.get('name'),
                    stock_data.get('comment', ''),
                    images_json,
                    stock_id
                ))
                return cursor.rowcount > 0
        except Exception as e:
            print(f"更新选股记录失败: {e}")
            return False
    
    def delete_stock(self, stock_id: int) -> bool:
        """删除选股记录（关联的交易记录会自动删除）"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM stocks WHERE id = ?', (stock_id,))
                return cursor.rowcount > 0
        except Exception as e:
            print(f"删除选股记录失败: {e}")
            return False
    
    def create_trade(self, trade_data: Dict[str, Any]) -> Optional[int]:
        """创建交易记录，返回自增ID"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO trades (date, code, name, type, price, trade_quantity, quantity, amount)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    trade_data['date'],
                    trade_data['code'],
                    trade_data['name'],
                    trade_data['type'],
                    trade_data['price'],
                    trade_data['trade_quantity'],
                    trade_data['quantity'],
                    trade_data['amount']
                ))
                return cursor.lastrowid
        except sqlite3.IntegrityError as e:
            print(f"创建交易记录失败（外键约束）: {e}")
            return None
        except Exception as e:
            print(f"创建交易记录失败: {e}")
            return None
    
    def get_trade(self, trade_id: int) -> Optional[Dict[str, Any]]:
        """获取单个交易记录"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM trades WHERE id = ?', (trade_id,))
            row = cursor.fetchone()
            if row:
                return self._row_to_dict(row)
            return None
    
    def get_trades(self,
                   date: Optional[str] = None,
                   start_date: Optional[str] = None,
                   end_date: Optional[str] = None,
                   trade_type: Optional[str] = None,
                   code: Optional[str] = None) -> List[Dict[str, Any]]:
        """获取交易记录列表，支持多种筛选条件"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = 'SELECT * FROM trades WHERE 1=1'
            params = []
            
            if date:
                query += ' AND date = ?'
                params.append(date)
            elif start_date and end_date:
                query += ' AND date BETWEEN ? AND ?'
                params.extend([start_date, end_date])
            elif start_date:
                query += ' AND date >= ?'
                params.append(start_date)
            elif end_date:
                query += ' AND date <= ?'
                params.append(end_date)
            
            if trade_type:
                query += ' AND type = ?'
                params.append(trade_type)
            
            if code:
                query += ' AND code = ?'
                params.append(code)
            
            query += ' ORDER BY date DESC, created_at DESC'
            cursor.execute(query, params)
            rows = cursor.fetchall()
            return [self._row_to_dict(row) for row in rows]
    
    def update_trade(self, trade_id: int, trade_data: Dict[str, Any]) -> bool:
        """更新交易记录"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE trades 
                    SET date = ?, code = ?, name = ?, type = ?, 
                        price = ?, trade_quantity = ?, quantity = ?, amount = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (
                    trade_data.get('date'),
                    trade_data.get('code'),
                    trade_data.get('name'),
                    trade_data.get('type'),
                    trade_data.get('price'),
                    trade_data.get('trade_quantity'),
                    trade_data.get('quantity'),
                    trade_data.get('amount'),
                    trade_id
                ))
                return cursor.rowcount > 0
        except Exception as e:
            print(f"更新交易记录失败: {e}")
            return False
    
    def delete_trade(self, trade_id: int) -> bool:
        """删除交易记录"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM trades WHERE id = ?', (trade_id,))
                return cursor.rowcount > 0
        except Exception as e:
            print(f"删除交易记录失败: {e}")
            return False
    
    def get_stock_statistics(self, start_date: Optional[str] = None, end_date: Optional[str] = None) -> Dict[str, Any]:
        """获取选股统计信息"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = 'SELECT COUNT(*) as total, COUNT(DISTINCT code) as unique_stocks FROM stocks WHERE 1=1'
            params = []
            
            if start_date and end_date:
                query += ' AND date BETWEEN ? AND ?'
                params.extend([start_date, end_date])
            elif start_date:
                query += ' AND date >= ?'
                params.append(start_date)
            elif end_date:
                query += ' AND date <= ?'
                params.append(end_date)
            
            cursor.execute(query, params)
            row = cursor.fetchone()
            return {
                'total_count': row['total'],
                'unique_stocks': row['unique_stocks']
            }
    
    def get_trade_statistics(self, start_date: Optional[str] = None, end_date: Optional[str] = None, 
                            code: Optional[str] = None) -> Dict[str, Any]:
        """获取交易统计信息"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = '''
                SELECT 
                    COUNT(*) as total_count,
                    SUM(CASE WHEN type = 'buy' THEN 1 ELSE 0 END) as buy_count,
                    SUM(CASE WHEN type = 'sell' THEN 1 ELSE 0 END) as sell_count,
                    SUM(CASE WHEN type = 'buy' THEN amount ELSE 0 END) as total_buy_amount,
                    SUM(CASE WHEN type = 'sell' THEN ABS(amount) ELSE 0 END) as total_sell_amount,
                    SUM(amount) as net_amount
                FROM trades WHERE 1=1
            '''
            params = []
            
            if start_date and end_date:
                query += ' AND date BETWEEN ? AND ?'
                params.extend([start_date, end_date])
            elif start_date:
                query += ' AND date >= ?'
                params.append(start_date)
            elif end_date:
                query += ' AND date <= ?'
                params.append(end_date)
            
            if code:
                query += ' AND code = ?'
                params.append(code)
            
            cursor.execute(query, params)
            row = cursor.fetchone()
            return {
                'total_count': row['total_count'] or 0,
                'buy_count': row['buy_count'] or 0,
                'sell_count': row['sell_count'] or 0,
                'total_buy_amount': row['total_buy_amount'] or 0.0,
                'total_sell_amount': row['total_sell_amount'] or 0.0,
                'net_amount': row['net_amount'] or 0.0
            }
    
    # ========== 交易评价操作 ==========
    
    def create_evaluation(self, evaluation_data: Dict[str, Any]) -> Optional[int]:
        """创建交易评价，返回自增ID"""
        try:
            # 验证必填字段
            if 'trade_id' not in evaluation_data:
                print(f"[ERROR] 创建交易评价失败: trade_id字段缺失")
                return None
            
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO trade_evaluations (trade_id, thinking, reflection)
                    VALUES (?, ?, ?)
                ''', (
                    evaluation_data['trade_id'],
                    evaluation_data.get('thinking', ''),
                    evaluation_data.get('reflection', '')
                ))
                return cursor.lastrowid
        except sqlite3.IntegrityError as e:
            print(f"创建交易评价失败（外键约束）: {e}")
            return None
        except Exception as e:
            print(f"创建交易评价失败: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def get_evaluation(self, evaluation_id: int) -> Optional[Dict[str, Any]]:
        """获取单个交易评价"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM trade_evaluations WHERE id = ?', (evaluation_id,))
            row = cursor.fetchone()
            if row:
                return self._row_to_dict(row)
            return None
    
    def get_evaluations_by_trade(self, trade_id: int) -> List[Dict[str, Any]]:
        """获取指定交易的所有评价"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM trade_evaluations 
                WHERE trade_id = ? 
                ORDER BY created_at DESC
            ''', (trade_id,))
            rows = cursor.fetchall()
            return [self._row_to_dict(row) for row in rows]
    
    def update_evaluation(self, evaluation_id: int, evaluation_data: Dict[str, Any]) -> bool:
        """更新交易评价"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE trade_evaluations 
                    SET thinking = ?, reflection = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (
                    evaluation_data.get('thinking', ''),
                    evaluation_data.get('reflection', ''),
                    evaluation_id
                ))
                return cursor.rowcount > 0
        except Exception as e:
            print(f"更新交易评价失败: {e}")
            return False
    
    def delete_evaluation(self, evaluation_id: int) -> bool:
        """删除交易评价"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM trade_evaluations WHERE id = ?', (evaluation_id,))
                return cursor.rowcount > 0
        except Exception as e:
            print(f"删除交易评价失败: {e}")
            return False
    
    def _row_to_dict(self, row: sqlite3.Row, json_fields: List[str] = None) -> Dict[str, Any]:
        """将数据库行转换为字典，解析JSON字段"""
        if json_fields is None:
            json_fields = []
        
        result = dict(row)
        for field in json_fields:
            if field in result and result[field]:
                try:
                    result[field] = json.loads(result[field])
                except json.JSONDecodeError:
                    result[field] = []
        return result
