import logging
import logging
from logging.handlers import RotatingFileHandler
import os
from typing import Optional, List
from datetime import datetime

class LogManager:
    """日志管理器：支持控制台+文件双输出、轮转存储、级别筛选"""
    def __init__(self, log_dir: str = "./logs", log_level: str = "INFO"):
        self.log_dir = log_dir
        self.log_level = log_level.upper()
        # 日志文件命名（按日期区分）
        self.log_file = os.path.join(log_dir, f"ai_assistant_{self._get_today_date()}.log")
        
        # 初始化日志器（避免重复添加处理器）
        self.logger = logging.getLogger("LocalAIAssistant")
        self.logger.setLevel(self._get_log_level(self.log_level))
        self.logger.propagate = False  # 禁用父日志器传播
        
        # 日志格式（时间+级别+模块+内容）
        self.log_formatter = logging.Formatter(
            "%(asctime)s - %(levelname)s - %(custom_module)s - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        
        # 添加控制台和文件处理器
        self._add_console_handler()
        self._add_file_handler()

    def _get_today_date(self) -> str:
        """获取当前日期（格式：YYYYMMDD）"""
        return datetime.now().strftime("%Y%m%d")

    def _get_log_level(self, level_str: str) -> int:
        """将字符串日志级别转换为logging整数级别"""
        level_map = {
            "DEBUG": logging.DEBUG,
            "INFO": logging.INFO,
            "WARNING": logging.WARNING,
            "ERROR": logging.ERROR
        }
        return level_map.get(level_str, logging.INFO)

    def _add_console_handler(self) -> None:
        """添加控制台处理器（输出到终端）"""
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(self.log_formatter)
        self.logger.addHandler(console_handler)

    def _add_file_handler(self) -> None:
        """添加文件处理器（轮转存储：单个10MB，保留5个备份）"""
        if not os.path.exists(self.log_dir):
            os.makedirs(self.log_dir)
        file_handler = RotatingFileHandler(
            self.log_file,
            maxBytes=10 * 1024 * 1024,  # 单个日志文件最大10MB
            backupCount=5,              # 最多保留5个备份文件
            encoding="utf-8"            # 避免中文乱码
        )
        file_handler.setFormatter(self.log_formatter)
        self.logger.addHandler(file_handler)

    # 基础日志记录方法（支持指定模块名）
    def debug(self, message: str, module: Optional[str] = None) -> None:
        self.logger.debug(message, extra={"custom_module": module or "Unknown"})

    def info(self, message: str, module: Optional[str] = None) -> None:
        self.logger.info(message, extra={"custom_module": module or "Unknown"})

    def warning(self, message: str, module: Optional[str] = None) -> None:
        self.logger.warning(message, extra={"custom_module": module or "Unknown"})

    def error(self, message: str, module: Optional[str] = None) -> None:
        self.logger.error(message, extra={"custom_module": module or "Unknown"})

    def filter_log_by_level(self, 
                           target_level: str, 
                           log_file: Optional[str] = None, 
                           output_file: Optional[str] = None) -> List[str]:
        """
        按指定级别筛选日志（如筛选所有ERROR级日志）
        Args:
            target_level: 筛选的日志级别（DEBUG/INFO/WARNING/ERROR）
            log_file: 待筛选的日志文件路径（默认使用当天日志）
            output_file: 筛选结果输出文件路径（可选）
        Returns:
            筛选后的日志列表
        """
        target_level = target_level.upper()
        if target_level not in ["DEBUG", "INFO", "WARNING", "ERROR"]:
            raise ValueError(f"无效日志级别：{target_level}，仅支持4种标准级别")
        
        # 确定待筛选的日志文件
        log_file = log_file or self.log_file
        if not os.path.exists(log_file):
            self.warning(f"筛选目标文件不存在：{log_file}", module="log_manager")
            return []
        
        # 读取并筛选日志
        filtered_logs = []
        with open(log_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if f" - {target_level} - " in line:
                    filtered_logs.append(line)
        
        # 输出筛选结果（控制台+文件）
        if filtered_logs:
            print(f"\n✅ {target_level} 级日志共 {len(filtered_logs)} 条：")
            # 控制台最多打印前10条，避免刷屏
            for log in filtered_logs[:10]:
                print(log)
            if len(filtered_logs) > 10:
                print(f"...（省略剩余 {len(filtered_logs)-10} 条，可查看输出文件）")
            
            # 保存筛选结果到文件
            if output_file:
                output_dir = os.path.dirname(output_file)
                if not os.path.exists(output_dir):
                    os.makedirs(output_dir)
                with open(output_file, "w", encoding="utf-8") as f:
                    f.write("\n".join(filtered_logs))
                print(f"\n📁 筛选结果已保存至：{output_file}")
        else:
            print(f"\n⚠️  未找到 {target_level} 级日志")
        
        return filtered_logs