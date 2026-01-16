"""
HEIC 转换器源代码包
"""
from .config_manager import ConfigManager
from .logger import Logger, logger
from .converter import Converter, ConversionResult
from .history import HistoryManager

__all__ = [
    'ConfigManager',
    'Logger',
    'logger',
    'Converter',
    'ConversionResult',
    'HistoryManager'
]

__version__ = '2.0.0'