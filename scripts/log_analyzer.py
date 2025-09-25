#!/usr/bin/env python3
"""
Local AI Assistant 日志分析脚本
功能：分析日志文件、生成报告、问题诊断
"""

import os
import sys
import re
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from collections import defaultdict, Counter

class LogAnalyzer:
    def __init__(self):
        self.project_root = Path(__file__).parent.parent
        self.logs_dir = self.project_root / "logs"
        self.reports_dir = self.project_root / "log_reports"
        self.reports_dir.mkdir(exist_ok=True)
        
        # 日志级别映射
        self.log_levels = {
            "DEBUG": 10,
            "INFO": 20,
            "WARNING": 30,
            "ERROR": 40,
            "CRITICAL": 50
        }
        
        # 错误模式
        self.error_patterns = [
            (r"ConnectionError|TimeoutError|RequestException", "网络错误"),
            (r"ImportError|ModuleNotFoundError", "导入错误"),
            (r"KeyError|AttributeError|ValueError", "数据错误"),
            (r"FileNotFoundError|PermissionError", "文件错误"),
            (r"JSONDecodeError", "JSON解析错误"),
            (r"API.*[Kk]ey.*invalid|Authentication.*failed", "API认证错误"),
            (r"Rate.*limit|Too.*many.*requests", "API限流错误"),
            (r"Memory.*Error|OutOfMemory", "内存错误"),
            (r"Process.*failed|Service.*unavailable", "服务错误")
        ]
    
    def find_log_files(self) -> List[Path]:
        """查找所有日志文件"""
        if not self.logs_dir.exists():
            print("⚠️  日志目录不存在")
            return []
        
        log_files = []
        for pattern in ["*.log", "*.txt"]:
            log_files.extend(self.logs_dir.glob(pattern))
        
        # 按修改时间排序
        log_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
        
        print(f"📁 找到 {len(log_files)} 个日志文件:")
        for log_file in log_files:
            size = log_file.stat().st_size
            mtime = datetime.fromtimestamp(log_file.stat().st_mtime)
            print(f"   • {log_file.name} ({size} bytes, {mtime.strftime('%Y-%m-%d %H:%M')})")
        
        return log_files
    
    def parse_log_entry(self, line: str) -> Optional[Dict]:
        """解析单行日志"""
        # 标准日志格式: YYYY-MM-DD HH:MM:SS,mmm - LEVEL - MESSAGE
        pattern = r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2},\d{3}) - (\w+) - (.+)"
        match = re.match(pattern, line.strip())
        
        if match:
            timestamp_str, level, message = match.groups()
            try:
                timestamp = datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S,%f")
                return {
                    "timestamp": timestamp,
                    "level": level,
                    "message": message,
                    "raw_line": line.strip()
                }
            except ValueError:
                pass
        
        # 如果标准格式不匹配，尝试其他格式
        return self.parse_alternative_formats(line)
    
    def parse_alternative_formats(self, line: str) -> Optional[Dict]:
        """解析其他日志格式"""
        # 简单格式: [LEVEL] MESSAGE
        pattern = r"\[(\w+)\] (.+)"
        match = re.match(pattern, line.strip())
        if match:
            level, message = match.groups()
            return {
                "timestamp": datetime.now(),  # 使用当前时间作为默认
                "level": level,
                "message": message,
                "raw_line": line.strip()
            }
        
        return None
    
    def analyze_log_file(self, log_file: Path) -> Dict:
        """分析单个日志文件"""
        print(f"📖 分析日志文件: {log_file.name}")
        
        stats = {
            "file_name": log_file.name,
            "file_size": log_file.stat().st_size,
            "file_mtime": log_file.stat().st_mtime,
            "total_lines": 0,
            "parsed_lines": 0,
            "log_levels": Counter(),
            "errors": [],
            "warnings": [],
            "error_patterns": Counter(),
            "timeline": defaultdict(int),
            "unique_messages": Counter()
        }
        
        try:
            with open(log_file, 'r', encoding='utf-8', errors='ignore') as f:
                for line_num, line in enumerate(f, 1):
                    stats["total_lines"] += 1
                    
                    entry = self.parse_log_entry(line)
                    if entry:
                        stats["parsed_lines"] += 1
                        stats["log_levels"][entry["level"]] += 1
                        
                        # 统计时间线（按小时）
                        hour_key = entry["timestamp"].strftime("%Y-%m-%d %H:00")
                        stats["timeline"][hour_key] += 1
                        
                        # 收集错误和警告
                        if entry["level"] in ["ERROR", "CRITICAL"]:
                            stats["errors"].append({
                                "line_num": line_num,
                                "timestamp": entry["timestamp"],
                                "message": entry["message"]
                            })
                        elif entry["level"] == "WARNING":
                            stats["warnings"].append({
                                "line_num": line_num,
                                "timestamp": entry["timestamp"],
                                "message": entry["message"]
                            })
                        
                        # 匹配错误模式
                        for pattern, error_type in self.error_patterns:
                            if re.search(pattern, entry["message"], re.IGNORECASE):
                                stats["error_patterns"][error_type] += 1
                        
                        # 统计独特消息
                        message_key = re.sub(r'\d+', 'X', entry["message"][:100])  # 简化消息用于统计
                        stats["unique_messages"][message_key] += 1
        
        except Exception as e:
            print(f"❌ 分析文件失败 {log_file.name}: {e}")
            stats["error"] = str(e)
        
        return stats
    
    def generate_summary_report(self, all_stats: List[Dict]) -> Dict:
        """生成汇总报告"""
        print("📊 生成汇总报告...")
        
        summary = {
            "analysis_time": datetime.now().isoformat(),
            "total_files": len(all_stats),
            "total_size": sum(s.get("file_size", 0) for s in all_stats),
            "total_lines": sum(s.get("total_lines", 0) for s in all_stats),
            "total_parsed": sum(s.get("parsed_lines", 0) for s in all_stats),
            "combined_levels": Counter(),
            "combined_errors": Counter(),
            "top_error_patterns": Counter(),
            "recent_errors": [],
            "health_score": 0
        }
        
        # 合并统计数据
        for stats in all_stats:
            if "log_levels" in stats:
                summary["combined_levels"].update(stats["log_levels"])
            if "error_patterns" in stats:
                summary["top_error_patterns"].update(stats["error_patterns"])
            
            # 收集最近的错误
            for error in stats.get("errors", []):
                summary["recent_errors"].append({
                    "file": stats["file_name"],
                    "timestamp": error["timestamp"],
                    "message": error["message"]
                })
        
        # 按时间排序最近错误
        summary["recent_errors"].sort(
            key=lambda x: x["timestamp"], 
            reverse=True
        )
        summary["recent_errors"] = summary["recent_errors"][:20]  # 只保留最近20个
        
        # 计算健康分数 (0-100)
        total_logs = summary["total_parsed"]
        if total_logs > 0:
            error_count = summary["combined_levels"].get("ERROR", 0) + summary["combined_levels"].get("CRITICAL", 0)
            warning_count = summary["combined_levels"].get("WARNING", 0)
            error_ratio = error_count / total_logs
            warning_ratio = warning_count / total_logs
            
            # 健康分数算法
            health_score = 100
            health_score -= min(error_ratio * 500, 50)  # 错误最多扣50分
            health_score -= min(warning_ratio * 200, 30)  # 警告最多扣30分
            summary["health_score"] = max(0, int(health_score))
        
        return summary
    
    def generate_detailed_report(self, summary: Dict, all_stats: List[Dict]) -> str:
        """生成详细的文本报告"""
        report_lines = [
            "# Local AI Assistant 日志分析报告",
            f"生成时间: {summary['analysis_time']}",
            "",
            "## 📊 总体统计",
            f"- 分析文件数: {summary['total_files']}",
            f"- 总文件大小: {summary['total_size'] / 1024 / 1024:.2f} MB",
            f"- 总日志行数: {summary['total_lines']}",
            f"- 成功解析行数: {summary['total_parsed']}",
            f"- 解析成功率: {summary['total_parsed'] / max(summary['total_lines'], 1) * 100:.1f}%",
            f"- 系统健康分数: {summary['health_score']}/100",
            ""
        ]
        
        # 日志级别分布
        if summary['combined_levels']:
            report_lines.extend([
                "## 📈 日志级别分布",
                ""
            ])
            for level, count in summary['combined_levels'].most_common():
                percentage = count / summary['total_parsed'] * 100
                report_lines.append(f"- {level}: {count} ({percentage:.1f}%)")
            report_lines.append("")
        
        # 错误模式分析
        if summary['top_error_patterns']:
            report_lines.extend([
                "## 🚨 主要错误模式",
                ""
            ])
            for pattern, count in summary['top_error_patterns'].most_common(10):
                report_lines.append(f"- {pattern}: {count} 次")
            report_lines.append("")
        
        # 最近错误
        if summary['recent_errors']:
            report_lines.extend([
                "## 🔥 最近错误 (前10条)",
                ""
            ])
            for error in summary['recent_errors'][:10]:
                timestamp = error['timestamp'].strftime('%Y-%m-%d %H:%M:%S')
                report_lines.append(f"- [{timestamp}] {error['file']}: {error['message'][:100]}...")
            report_lines.append("")
        
        # 文件详情
        report_lines.extend([
            "## 📁 文件详情",
            ""
        ])
        for stats in all_stats:
            if "error" in stats:
                status = f"❌ 分析失败: {stats['error']}"
            else:
                error_count = stats['log_levels'].get('ERROR', 0) + stats['log_levels'].get('CRITICAL', 0)
                warning_count = stats['log_levels'].get('WARNING', 0)
                status = f"✅ {stats['parsed_lines']} 行已解析, {error_count} 错误, {warning_count} 警告"
            
            report_lines.extend([
                f"### {stats['file_name']}",
                f"- 状态: {status}",
                f"- 文件大小: {stats.get('file_size', 0) / 1024:.1f} KB",
                ""
            ])
        
        # 建议
        report_lines.extend([
            "## 💡 建议",
            ""
        ])
        
        if summary['health_score'] >= 80:
            report_lines.append("- ✅ 系统运行良好，日志健康")
        elif summary['health_score'] >= 60:
            report_lines.append("- ⚠️  系统运行基本正常，建议关注警告信息")
        else:
            report_lines.append("- 🚨 系统存在较多问题，需要及时处理错误")
        
        if summary['top_error_patterns']:
            top_pattern = summary['top_error_patterns'].most_common(1)[0][0]
            report_lines.append(f"- 🔍 重点关注 '{top_pattern}' 相关问题")
        
        return "\n".join(report_lines)
    
    def save_reports(self, summary: Dict, all_stats: List[Dict], detailed_report: str):
        """保存分析报告"""
        timestamp = int(time.time())
        
        # 保存 JSON 格式的详细数据
        json_file = self.reports_dir / f"log_analysis_{timestamp}.json"
        report_data = {
            "summary": summary,
            "file_stats": all_stats,
            "timestamp": timestamp
        }
        
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False, default=str)
        
        # 保存 Markdown 格式的可读报告
        md_file = self.reports_dir / f"log_analysis_{timestamp}.md"
        with open(md_file, 'w', encoding='utf-8') as f:
            f.write(detailed_report)
        
        print(f"📋 分析报告已保存:")
        print(f"   JSON 数据: {json_file}")
        print(f"   Markdown 报告: {md_file}")
        
        return json_file, md_file
    
    def analyze_all_logs(self, time_filter: Optional[int] = None):
        """分析所有日志文件"""
        print("🔍 Local AI Assistant 日志分析器")
        print("=" * 50)
        
        log_files = self.find_log_files()
        if not log_files:
            print("❌ 没有找到日志文件")
            return False
        
        # 时间过滤
        if time_filter:
            cutoff_time = time.time() - (time_filter * 24 * 3600)
            log_files = [f for f in log_files if f.stat().st_mtime > cutoff_time]
            print(f"🕒 只分析最近 {time_filter} 天的日志，共 {len(log_files)} 个文件")
        
        # 分析每个文件
        all_stats = []
        for log_file in log_files:
            stats = self.analyze_log_file(log_file)
            all_stats.append(stats)
        
        # 生成报告
        summary = self.generate_summary_report(all_stats)
        detailed_report = self.generate_detailed_report(summary, all_stats)
        
        # 显示简要结果
        print("\n" + "=" * 50)
        print(f"📊 分析完成！系统健康分数: {summary['health_score']}/100")
        
        if summary['health_score'] >= 80:
            print("✅ 系统运行良好")
        elif summary['health_score'] >= 60:
            print("⚠️  系统运行正常，有少量问题")
        else:
            print("🚨 系统存在较多问题，需要关注")
        
        # 保存报告
        json_file, md_file = self.save_reports(summary, all_stats, detailed_report)
        
        return True

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Local AI Assistant 日志分析器")
    parser.add_argument("--days", "-d", type=int, help="只分析最近N天的日志")
    parser.add_argument("--output", "-o", help="指定输出目录")
    
    args = parser.parse_args()
    
    analyzer = LogAnalyzer()
    
    if args.output:
        analyzer.reports_dir = Path(args.output)
        analyzer.reports_dir.mkdir(exist_ok=True)
    
    success = analyzer.analyze_all_logs(time_filter=args.days)
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()