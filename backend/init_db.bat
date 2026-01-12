@echo off
REM 数据库初始化脚本启动器
cd /d %~dp0
python database\init_db.py
pause
