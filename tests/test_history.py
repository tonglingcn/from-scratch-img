"""
Deepin HEIC 批量转换器 - 测试模块

Copyright (c) 2026 kookboy (Deepin社区用户)
All rights reserved.

本软件仅供学习和个人使用。
未经作者书面许可，不得用于商业目的。
"""

"""
历史记录管理器测试
"""
import pytest
import tempfile
import os
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.history import HistoryManager


class TestHistoryManager:
    """历史记录管理器测试类"""

    def test_add_record(self):
        """测试添加记录"""
        with tempfile.TemporaryDirectory() as tmpdir:
            history = HistoryManager(tmpdir)

            success = history.add_record(
                input_path="/path/to/input.heic",
                output_path="/path/to/output.jpg",
                format="jpg",
                quality=90,
                success=True,
                duration=1.5
            )

            assert success is True
            assert len(history.history) == 1

    def test_get_recent_records(self):
        """测试获取最近记录"""
        with tempfile.TemporaryDirectory() as tmpdir:
            history = HistoryManager(tmpdir)

            # 添加多条记录
            for i in range(10):
                history.add_record(
                    input_path=f"/path/to/input_{i}.heic",
                    output_path=f"/path/to/output_{i}.jpg",
                    format="jpg",
                    quality=90,
                    success=True
                )

            # 获取最近 5 条
            recent = history.get_recent_records(limit=5)
            assert len(recent) == 5

    def test_get_successful_records(self):
        """测试获取成功记录"""
        with tempfile.TemporaryDirectory() as tmpdir:
            history = HistoryManager(tmpdir)

            # 添加成功和失败的记录
            history.add_record(
                input_path="/path/to/success.heic",
                output_path="/path/to/output.jpg",
                format="jpg",
                quality=90,
                success=True
            )
            history.add_record(
                input_path="/path/to/failed.heic",
                output_path="/path/to/output.jpg",
                format="jpg",
                quality=90,
                success=False,
                error="Test error"
            )

            successful = history.get_successful_records()
            assert len(successful) == 1
            assert successful[0]["success"] is True

    def test_get_failed_records(self):
        """测试获取失败记录"""
        with tempfile.TemporaryDirectory() as tmpdir:
            history = HistoryManager(tmpdir)

            # 添加成功和失败的记录
            history.add_record(
                input_path="/path/to/success.heic",
                output_path="/path/to/output.jpg",
                format="jpg",
                quality=90,
                success=True
            )
            history.add_record(
                input_path="/path/to/failed.heic",
                output_path="/path/to/output.jpg",
                format="jpg",
                quality=90,
                success=False,
                error="Test error"
            )

            failed = history.get_failed_records()
            assert len(failed) == 1
            assert failed[0]["success"] is False
            assert failed[0]["error"] == "Test error"

    def test_get_statistics(self):
        """测试获取统计信息"""
        with tempfile.TemporaryDirectory() as tmpdir:
            history = HistoryManager(tmpdir)

            # 添加多条记录
            for i in range(8):
                history.add_record(
                    input_path=f"/path/to/input_{i}.heic",
                    output_path=f"/path/to/output_{i}.jpg",
                    format="jpg",
                    quality=90,
                    success=(i < 6),  # 前 6 个成功，后 2 个失败
                    duration=1.0 if i < 6 else None  # 只有成功的记录有 duration
                )

            stats = history.get_statistics()
            assert stats["total_conversions"] == 8
            assert stats["successful"] == 6
            assert stats["failed"] == 2
            assert stats["success_rate"] == 75.0
            assert stats["total_duration"] == 6.0  # 只有成功的记录有 duration

    def test_clear_history(self):
        """测试清空历史"""
        with tempfile.TemporaryDirectory() as tmpdir:
            history = HistoryManager(tmpdir)

            # 添加记录
            history.add_record(
                input_path="/path/to/input.heic",
                output_path="/path/to/output.jpg",
                format="jpg",
                quality=90,
                success=True
            )

            assert len(history.history) == 1

            # 清空历史
            history.clear_history()
            assert len(history.history) == 0

    def test_save_and_load(self):
        """测试保存和加载"""
        with tempfile.TemporaryDirectory() as tmpdir:
            # 创建历史管理器并添加记录
            history1 = HistoryManager(tmpdir)
            history1.add_record(
                input_path="/path/to/input.heic",
                output_path="/path/to/output.jpg",
                format="jpg",
                quality=90,
                success=True
            )

            # 创建新的历史管理器实例并加载
            history2 = HistoryManager(tmpdir)
            assert len(history2.history) == 1
            assert history2.history[0]["input_path"] == "/path/to/input.heic"