"""
Deepin HEIC 批量转换器 - 模块

Copyright (c) 2026 kookboy (Deepin社区用户)
All rights reserved.

本软件仅供学习和个人使用。
未经作者书面许可，不得用于商业目的。
"""

"""
日志管理模块
提供统一的日志记录功能
"""
import logging
import os
from pathlib import Path
from datetime import datetime
from typing import Optional


class Logger:
    """日志管理器"""

    _instance = None
    _initialized = False

    def __new__(cls, *args, **kwargs):
        """单例模式"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, log_dir: Optional[str] = None, log_level: int = logging.INFO):
        """
        初始化日志管理器

        Args:
            log_dir: 日志目录，默认为 ~/.local/share/from-scratch-img/logs/
            log_level: 日志级别
        """
        if self._initialized:
            return

        if log_dir:
            self.log_dir = Path(log_dir)
        else:
            self.log_dir = Path.home() / ".local" / "share" / "from-scratch-img" / "logs"

        self.log_dir.mkdir(parents=True, exist_ok=True)

        # 创建日志文件名（按日期）
        log_filename = f"from-scratch-img_{datetime.now().strftime('%Y%m%d')}.log"
        self.log_file = self.log_dir / log_filename

        # 配置日志
        self.logger = logging.getLogger("HEICConverter")
        self.logger.setLevel(log_level)

        # 避免重复添加处理器
        if not self.logger.handlers:
            # 文件处理器
            file_handler = logging.FileHandler(self.log_file, encoding='utf-8')
            file_handler.setLevel(log_level)
            file_formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            file_handler.setFormatter(file_formatter)
            self.logger.addHandler(file_handler)

            # 控制台处理器
            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.WARNING)
            console_formatter = logging.Formatter('%(levelname)s: %(message)s')
            console_handler.setFormatter(console_formatter)
            self.logger.addHandler(console_handler)

        self._initialized = True

    def debug(self, message: str):
        """记录调试信息"""
        self.logger.debug(message)

    def info(self, message: str):
        """记录一般信息"""
        self.logger.info(message)

    def warning(self, message: str):
        """记录警告信息"""
        self.logger.warning(message)

    def error(self, message: str, exc_info: bool = False):
        """
        记录错误信息

        Args:
            message: 错误消息
            exc_info: 是否包含异常堆栈信息
        """
        self.logger.error(message, exc_info=exc_info)

    def critical(self, message: str, exc_info: bool = False):
        """
        记录严重错误信息

        Args:
            message: 错误消息
            exc_info: 是否包含异常堆栈信息
        """
        self.logger.critical(message, exc_info=exc_info)

    def log_conversion(self, input_path: str, output_path: str, status: str, error: Optional[str] = None):
        """
        记录转换操作

        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径
            status: 转换状态（success/failed）
            error: 错误信息（如果失败）
        """
        if status == "success":
            self.info(f"转换成功: {input_path} -> {output_path}")
        else:
            self.error(f"转换失败: {input_path} - {error}" if error else f"转换失败: {input_path}")

    def get_log_file(self) -> Path:
        """获取当前日志文件路径"""
        return self.log_file

    def cleanup_old_logs(self, days: int = 30):
        """
        清理旧日志文件

        Args:
            days: 保留天数
        """
        try:
            import time
            current_time = time.time()
            cutoff_time = current_time - (days * 24 * 60 * 60)

            for log_file in self.log_dir.glob("from-scratch-img_*.log"):
                if log_file.stat().st_mtime < cutoff_time:
                    log_file.unlink()
                    self.info(f"删除旧日志文件: {log_file}")
        except Exception as e:
            self.error(f"清理旧日志失败: {e}")


# 全局日志实例
logger = Logger()