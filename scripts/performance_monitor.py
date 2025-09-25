#!/usr/bin/env python3
"""
Local AI Assistant 性能监控脚本
功能：监控系统资源使用、API响应时间、服务状态
"""

import os
import sys
import time
import json
import psutil
import requests
import threading
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from collections import defaultdict, deque

class PerformanceMonitor:
    def __init__(self):
        self.project_root = Path(__file__).parent.parent
        self.data_dir = self.project_root / "performance_data"
        self.data_dir.mkdir(exist_ok=True)
        
        # 监控配置
        self.monitoring = False
        self.monitor_interval = 10  # 秒
        self.history_limit = 1000   # 保留的历史记录数量
        
        # 数据存储
        self.metrics_history = defaultdict(lambda: deque(maxlen=self.history_limit))
        self.api_response_times = defaultdict(lambda: deque(maxlen=100))
        
        # 服务端点
        self.services = {
            "ollama": "http://127.0.0.1:11434/api/tags",
            "milvus": "http://127.0.0.1:19530/health"
        }
        
        # 性能阈值
        self.thresholds = {
            "cpu_percent": 80,
            "memory_percent": 85,
            "disk_percent": 90,
            "api_response_time": 5.0,  # 秒
            "service_timeout": 10.0    # 秒
        }
    
    def get_system_metrics(self) -> Dict:
        """获取系统性能指标"""
        try:
            # CPU 使用率
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()
            
            # 内存使用情况
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            memory_used_gb = memory.used / (1024**3)
            memory_total_gb = memory.total / (1024**3)
            
            # 磁盘使用情况
            disk = psutil.disk_usage(str(self.project_root))
            disk_percent = (disk.used / disk.total) * 100
            disk_used_gb = disk.used / (1024**3)
            disk_total_gb = disk.total / (1024**3)
            
            # 网络 I/O
            net_io = psutil.net_io_counters()
            if net_io is None:
                # 如果无法获取网络统计信息，使用默认值
                network_stats = {
                    'bytes_sent': 0,
                    'bytes_recv': 0,
                    'packets_sent': 0,
                    'packets_recv': 0
                }
            else:
                network_stats = {
                    'bytes_sent': getattr(net_io, 'bytes_sent', 0),
                    'bytes_recv': getattr(net_io, 'bytes_recv', 0),
                    'packets_sent': getattr(net_io, 'packets_sent', 0),
                    'packets_recv': getattr(net_io, 'packets_recv', 0)
                }
            
            # 进程信息
            python_processes = []
            for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
                try:
                    proc_info = proc.info  # type: ignore
                    if proc_info and 'name' in proc_info and proc_info['name'] and 'python' in proc_info['name'].lower():
                        python_processes.append({
                            'pid': proc_info['pid'],
                            'name': proc_info['name'],
                            'cpu_percent': proc_info['cpu_percent'],
                            'memory_percent': proc_info['memory_percent']
                        })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            return {
                'timestamp': datetime.now().isoformat(),
                'cpu': {
                    'percent': cpu_percent,
                    'count': cpu_count
                },
                'memory': {
                    'percent': memory_percent,
                    'used_gb': memory_used_gb,
                    'total_gb': memory_total_gb
                },
                'disk': {
                    'percent': disk_percent,
                    'used_gb': disk_used_gb,
                    'total_gb': disk_total_gb
                },
                'network': network_stats,
                'python_processes': python_processes
            }
        
        except Exception as e:
            return {'error': str(e), 'timestamp': datetime.now().isoformat()}
    
    def check_service_health(self, service_name: str, url: str) -> Dict:
        """检查服务健康状态"""
        start_time = time.time()
        
        try:
            response = requests.get(url, timeout=self.thresholds["service_timeout"])
            response_time = time.time() - start_time
            
            status = {
                'service': service_name,
                'url': url,
                'status': 'healthy' if response.status_code == 200 else 'degraded',
                'status_code': response.status_code,
                'response_time': response_time,
                'timestamp': datetime.now().isoformat()
            }
            
            # 记录响应时间
            self.api_response_times[service_name].append(response_time)
            
            return status
        
        except requests.exceptions.Timeout:
            return {
                'service': service_name,
                'url': url,
                'status': 'timeout',
                'response_time': time.time() - start_time,
                'timestamp': datetime.now().isoformat()
            }
        
        except requests.exceptions.RequestException as e:
            return {
                'service': service_name,
                'url': url,
                'status': 'error',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def check_all_services(self) -> List[Dict]:
        """检查所有服务健康状态"""
        results = []
        for service_name, url in self.services.items():
            result = self.check_service_health(service_name, url)
            results.append(result)
        return results
    
    def analyze_performance_trends(self) -> Dict:
        """分析性能趋势"""
        if not self.metrics_history:
            return {}
        
        analysis = {}
        
        # 分析最近的指标
        recent_metrics = list(self.metrics_history['system'])[-10:]  # 最近10次记录
        if recent_metrics:
            # CPU 趋势
            cpu_values = [m['cpu']['percent'] for m in recent_metrics if 'cpu' in m]
            if cpu_values:
                analysis['cpu'] = {
                    'avg': sum(cpu_values) / len(cpu_values),
                    'max': max(cpu_values),
                    'trend': 'increasing' if len(cpu_values) > 1 and cpu_values[-1] > cpu_values[0] else 'stable'
                }
            
            # 内存趋势
            memory_values = [m['memory']['percent'] for m in recent_metrics if 'memory' in m]
            if memory_values:
                analysis['memory'] = {
                    'avg': sum(memory_values) / len(memory_values),
                    'max': max(memory_values),
                    'trend': 'increasing' if len(memory_values) > 1 and memory_values[-1] > memory_values[0] else 'stable'
                }
        
        # 分析 API 响应时间
        for service_name, response_times in self.api_response_times.items():
            if response_times:
                times = list(response_times)
                analysis[f'{service_name}_api'] = {
                    'avg_response_time': sum(times) / len(times),
                    'max_response_time': max(times),
                    'min_response_time': min(times),
                    'samples': len(times)
                }
        
        return analysis
    
    def generate_performance_report(self) -> str:
        """生成性能报告"""
        current_metrics = self.get_system_metrics()
        service_status = self.check_all_services()
        trends = self.analyze_performance_trends()
        
        report_lines = [
            "# Local AI Assistant 性能报告",
            f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "## 📊 当前系统状态"
        ]
        
        if 'error' not in current_metrics:
            report_lines.extend([
                f"- CPU 使用率: {current_metrics['cpu']['percent']:.1f}%",
                f"- 内存使用率: {current_metrics['memory']['percent']:.1f}% ({current_metrics['memory']['used_gb']:.1f}GB / {current_metrics['memory']['total_gb']:.1f}GB)",
                f"- 磁盘使用率: {current_metrics['disk']['percent']:.1f}% ({current_metrics['disk']['used_gb']:.1f}GB / {current_metrics['disk']['total_gb']:.1f}GB)",
                f"- Python 进程数: {len(current_metrics.get('python_processes', []))}"
            ])
            
            # 检查阈值警告
            warnings = []
            if current_metrics['cpu']['percent'] > self.thresholds['cpu_percent']:
                warnings.append(f"⚠️  CPU 使用率过高: {current_metrics['cpu']['percent']:.1f}%")
            if current_metrics['memory']['percent'] > self.thresholds['memory_percent']:
                warnings.append(f"⚠️  内存使用率过高: {current_metrics['memory']['percent']:.1f}%")
            if current_metrics['disk']['percent'] > self.thresholds['disk_percent']:
                warnings.append(f"⚠️  磁盘使用率过高: {current_metrics['disk']['percent']:.1f}%")
            
            if warnings:
                report_lines.extend(["", "### ⚠️  性能警告"] + warnings)
        
        # 服务状态
        report_lines.extend(["", "## 🔧 服务状态"])
        
        for service in service_status:
            status_icon = {
                'healthy': '✅',
                'degraded': '⚠️ ',
                'timeout': '⏰',
                'error': '❌'
            }.get(service['status'], '❓')
            
            if 'response_time' in service:
                response_info = f" ({service['response_time']:.2f}s)"
            else:
                response_info = ""
            
            report_lines.append(f"- {service['service']}: {status_icon} {service['status'].upper()}{response_info}")
        
        # 性能趋势
        if trends:
            report_lines.extend(["", "## 📈 性能趋势"])
            
            if 'cpu' in trends:
                cpu_status = "🔺" if trends['cpu']['trend'] == 'increasing' else "➡️ "
                report_lines.append(f"- CPU: {cpu_status} 平均 {trends['cpu']['avg']:.1f}%, 峰值 {trends['cpu']['max']:.1f}%")
            
            if 'memory' in trends:
                mem_status = "🔺" if trends['memory']['trend'] == 'increasing' else "➡️ "
                report_lines.append(f"- 内存: {mem_status} 平均 {trends['memory']['avg']:.1f}%, 峰值 {trends['memory']['max']:.1f}%")
            
            # API 响应时间
            for key, data in trends.items():
                if key.endswith('_api'):
                    service_name = key.replace('_api', '')
                    avg_time = data['avg_response_time']
                    status_icon = "⚠️ " if avg_time > self.thresholds['api_response_time'] else "✅"
                    report_lines.append(f"- {service_name} API: {status_icon} 平均响应 {avg_time:.2f}s")
        
        # 建议
        report_lines.extend(["", "## 💡 优化建议"])
        
        suggestions = []
        if 'cpu' in trends and trends['cpu']['avg'] > 70:
            suggestions.append("- 考虑优化 CPU 密集型操作")
        if 'memory' in trends and trends['memory']['avg'] > 75:
            suggestions.append("- 监控内存泄漏，考虑增加内存或优化内存使用")
        
        any_slow_api = any(
            data.get('avg_response_time', 0) > self.thresholds['api_response_time']
            for key, data in trends.items() if key.endswith('_api')
        )
        if any_slow_api:
            suggestions.append("- 检查网络连接和服务响应时间")
        
        if not suggestions:
            suggestions.append("- 系统运行良好，继续保持！")
        
        report_lines.extend(suggestions)
        
        return "\n".join(report_lines)
    
    def save_metrics(self, metrics: Dict, category: str = 'system'):
        """保存性能指标"""
        self.metrics_history[category].append(metrics)
        
        # 定期保存到文件
        if len(self.metrics_history[category]) % 50 == 0:  # 每50条记录保存一次
            self.save_to_file()
    
    def save_to_file(self):
        """保存数据到文件"""
        timestamp = int(time.time())
        data_file = self.data_dir / f"metrics_{timestamp}.json"
        
        # 转换 deque 为 list 以便 JSON 序列化
        data = {
            'metrics_history': {k: list(v) for k, v in self.metrics_history.items()},
            'api_response_times': {k: list(v) for k, v in self.api_response_times.items()},
            'timestamp': timestamp,
            'thresholds': self.thresholds
        }
        
        with open(data_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)
    
    def load_from_file(self, data_file: Path):
        """从文件加载数据"""
        try:
            with open(data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 恢复数据结构
            for category, history in data.get('metrics_history', {}).items():
                self.metrics_history[category] = deque(history, maxlen=self.history_limit)
            
            for service, times in data.get('api_response_times', {}).items():
                self.api_response_times[service] = deque(times, maxlen=100)
            
            print(f"✅ 已从 {data_file} 加载历史数据")
        
        except Exception as e:
            print(f"⚠️  加载数据失败 {data_file}: {e}")
    
    def start_monitoring(self, duration: Optional[int] = None):
        """开始监控"""
        print(f"🔍 开始性能监控 (间隔: {self.monitor_interval}s)")
        if duration:
            print(f"⏰ 监控时长: {duration}s")
        
        self.monitoring = True
        start_time = time.time()
        
        try:
            while self.monitoring:
                # 收集系统指标
                metrics = self.get_system_metrics()
                self.save_metrics(metrics, 'system')
                
                # 检查服务状态
                services = self.check_all_services()
                for service in services:
                    self.save_metrics(service, 'services')
                
                # 显示简要状态
                if 'error' not in metrics:
                    cpu = metrics['cpu']['percent']
                    memory = metrics['memory']['percent']
                    print(f"📊 {datetime.now().strftime('%H:%M:%S')} - CPU: {cpu:.1f}% | 内存: {memory:.1f}%")
                
                # 检查是否达到时长限制
                if duration and (time.time() - start_time) >= duration:
                    break
                
                time.sleep(self.monitor_interval)
        
        except KeyboardInterrupt:
            print("\n⏹️  监控被用户中断")
        
        finally:
            self.monitoring = False
            self.save_to_file()
            print("💾 监控数据已保存")
    
    def stop_monitoring(self):
        """停止监控"""
        self.monitoring = False

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Local AI Assistant 性能监控器")
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # 实时监控命令
    monitor_parser = subparsers.add_parser('monitor', help='开始实时监控')
    monitor_parser.add_argument('--duration', '-d', type=int, help='监控时长（秒）')
    monitor_parser.add_argument('--interval', '-i', type=int, default=10, help='监控间隔（秒）')
    
    # 状态检查命令
    status_parser = subparsers.add_parser('status', help='检查当前状态')
    
    # 报告生成命令
    report_parser = subparsers.add_parser('report', help='生成性能报告')
    report_parser.add_argument('--save', '-s', help='保存报告到文件')
    
    # 服务检查命令
    service_parser = subparsers.add_parser('services', help='检查服务状态')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    monitor = PerformanceMonitor()
    
    if args.command == 'monitor':
        monitor.monitor_interval = args.interval
        monitor.start_monitoring(duration=args.duration)
    
    elif args.command == 'status':
        metrics = monitor.get_system_metrics()
        if 'error' not in metrics:
            print("📊 系统状态:")
            print(f"   CPU: {metrics['cpu']['percent']:.1f}%")
            print(f"   内存: {metrics['memory']['percent']:.1f}%")
            print(f"   磁盘: {metrics['disk']['percent']:.1f}%")
        else:
            print(f"❌ 获取系统状态失败: {metrics['error']}")
    
    elif args.command == 'report':
        report = monitor.generate_performance_report()
        
        if args.save:
            with open(args.save, 'w', encoding='utf-8') as f:
                f.write(report)
            print(f"📋 报告已保存到: {args.save}")
        else:
            print(report)
    
    elif args.command == 'services':
        services = monitor.check_all_services()
        print("🔧 服务状态:")
        for service in services:
            status_icon = {
                'healthy': '✅',
                'degraded': '⚠️ ',
                'timeout': '⏰',
                'error': '❌'
            }.get(service['status'], '❓')
            
            print(f"   {service['service']}: {status_icon} {service['status'].upper()}")

if __name__ == "__main__":
    main()