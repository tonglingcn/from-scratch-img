"""
Deepin HEIC 批量转换器 - 模块

Copyright (c) 2026 kookboy (Deepin社区用户)
All rights reserved.

本软件仅供学习和个人使用。
未经作者书面许可，不得用于商业目的。
"""

"""
转换历史记录模块
管理转换操作的历史记录
"""
import json
import os
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional


class HistoryManager:
    """历史记录管理器"""

    def __init__(self, history_dir: Optional[str] = None):
        """
        初始化历史记录管理器

        Args:
            history_dir: 历史记录目录，默认为 ~/.local/share/from-scratch-img/history/
        """
        if history_dir:
            self.history_dir = Path(history_dir)
        else:
            self.history_dir = Path.home() / ".local" / "share" / "from-scratch-img" / "history"

        self.history_file = self.history_dir / "conversion_history.json"
        self.history: List[Dict[str, Any]] = []
        self._ensure_history_dir()
        self.load()

    def _ensure_history_dir(self):
        """确保历史记录目录存在"""
        self.history_dir.mkdir(parents=True, exist_ok=True)

    def load(self) -> bool:
        """
        从文件加载历史记录

        Returns:
            加载成功返回 True
        """
        if not self.history_file.exists():
            return True

        try:
            with open(self.history_file, 'r', encoding='utf-8') as f:
                self.history = json.load(f)
            return True
        except Exception as e:
            print(f"加载历史记录失败: {e}")
            return False

    def save(self) -> bool:
        """
        保存历史记录到文件

        Returns:
            保存成功返回 True
        """
        try:
            self._ensure_history_dir()
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"保存历史记录失败: {e}")
            return False

    def add_record(
        self,
        input_path: str,
        output_path: str,
        format: str,
        quality: int,
        success: bool,
        error: Optional[str] = None,
        duration: Optional[float] = None
    ) -> bool:
        """
        添加一条转换记录

        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径
            format: 输出格式
            quality: 质量
            success: 是否成功
            error: 错误信息
            duration: 转换耗时

        Returns:
            添加成功返回 True
        """
        record = {
            "timestamp": datetime.now().isoformat(),
            "input_path": input_path,
            "output_path": output_path,
            "format": format,
            "quality": quality,
            "success": success,
            "error": error,
            "duration": duration
        }

        self.history.append(record)
        return self.save()

    def add_batch_records(self, results: List[Dict[str, Any]]) -> bool:
        """
        批量添加转换记录

        Args:
            results: 转换结果列表

        Returns:
            添加成功返回 True
        """
        for result in results:
            self.add_record(**result)
        return True

    def get_recent_records(self, limit: int = 50) -> List[Dict[str, Any]]:
        """
        获取最近的历史记录

        Args:
            limit: 返回记录数量限制

        Returns:
            历史记录列表
        """
        return self.history[-limit:] if self.history else []

    def get_successful_records(self, limit: int = 50) -> List[Dict[str, Any]]:
        """
        获取成功的历史记录

        Args:
            limit: 返回记录数量限制

        Returns:
            成功的历史记录列表
        """
        successful = [r for r in self.history if r.get("success", False)]
        return successful[-limit:] if successful else []

    def get_failed_records(self, limit: int = 50) -> List[Dict[str, Any]]:
        """
        获取失败的历史记录

        Args:
            limit: 返回记录数量限制

        Returns:
            失败的历史记录列表
        """
        failed = [r for r in self.history if not r.get("success", True)]
        return failed[-limit:] if failed else []

    def get_statistics(self) -> Dict[str, Any]:
        """
        获取统计信息

        Returns:
            统计信息字典
        """
        total = len(self.history)
        successful = len([r for r in self.history if r.get("success", False)])
        failed = total - successful

        total_duration = sum(r.get("duration", 0) for r in self.history if r.get("duration"))

        return {
            "total_conversions": total,
            "successful": successful,
            "failed": failed,
            "success_rate": (successful / total * 100) if total > 0 else 0,
            "total_duration": total_duration,
            "average_duration": (total_duration / successful) if successful > 0 else 0
        }

    def clear_history(self) -> bool:
        """
        清空历史记录

        Returns:
            清空成功返回 True
        """
        self.history = []
        return self.save()

    def cleanup_old_records(self, days: int = 30) -> int:
        """
        清理旧的历史记录

        Args:
            days: 保留天数

        Returns:
            删除的记录数量
        """
        try:
            import time
            current_time = time.time()
            cutoff_time = current_time - (days * 24 * 60 * 60)

            original_count = len(self.history)
            self.history = [
                r for r in self.history
                if datetime.fromisoformat(r["timestamp"]).timestamp() > cutoff_time
            ]
            deleted_count = original_count - len(self.history)

            if deleted_count > 0:
                self.save()

            return deleted_count
        except Exception as e:
            print(f"清理旧记录失败: {e}")
            return 0