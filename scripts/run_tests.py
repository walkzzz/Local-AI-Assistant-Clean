#!/usr/bin/env python3
"""
Local AI Assistant 测试运行脚本
功能：运行项目测试、生成报告、性能分析
"""

import os
import sys
import subprocess
import time
import json
from pathlib import Path
from typing import List, Dict, Optional

class TestRunner:
    def __init__(self):
        self.project_root = Path(__file__).parent.parent
        self.tests_dir = self.project_root / "tests"
        self.reports_dir = self.project_root / "test_reports"
        
        # 确保报告目录存在
        self.reports_dir.mkdir(exist_ok=True)
    
    def discover_test_files(self) -> List[Path]:
        """发现所有测试文件"""
        if not self.tests_dir.exists():
            print("❌ tests 目录不存在")
            return []
        
        test_files = list(self.tests_dir.glob("test_*.py"))
        print(f"📁 发现 {len(test_files)} 个测试文件:")
        for test_file in test_files:
            print(f"   • {test_file.name}")
        
        return test_files
    
    def run_single_test(self, test_file: Path, verbose: bool = False) -> Dict:
        """运行单个测试文件"""
        print(f"\n🧪 运行测试: {test_file.name}")
        
        start_time = time.time()
        
        try:
            cmd = [sys.executable, str(test_file)]
            if verbose:
                cmd.append("--verbose")
            
            result = subprocess.run(
                cmd,
                cwd=self.project_root,
                capture_output=True,
                text=True,
                timeout=300  # 5分钟超时
            )
            
            end_time = time.time()
            duration = end_time - start_time
            
            test_result = {
                "test_file": test_file.name,
                "success": result.returncode == 0,
                "duration": duration,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode
            }
            
            if result.returncode == 0:
                print(f"✅ {test_file.name} 通过 ({duration:.2f}s)")
            else:
                print(f"❌ {test_file.name} 失败 ({duration:.2f}s)")
                if result.stderr:
                    print(f"   错误: {result.stderr[:200]}...")
            
            return test_result
            
        except subprocess.TimeoutExpired:
            print(f"⏰ {test_file.name} 超时")
            return {
                "test_file": test_file.name,
                "success": False,
                "duration": 300,
                "stdout": "",
                "stderr": "测试超时",
                "returncode": -1
            }
        except Exception as e:
            print(f"💥 {test_file.name} 执行异常: {e}")
            return {
                "test_file": test_file.name,
                "success": False,
                "duration": 0,
                "stdout": "",
                "stderr": str(e),
                "returncode": -2
            }
    
    def run_pytest(self, verbose: bool = False) -> Dict:
        """使用 pytest 运行测试"""
        print("\n🔬 使用 pytest 运行测试...")
        
        try:
            # 检查是否安装了 pytest
            subprocess.run([sys.executable, "-c", "import pytest"], 
                         check=True, capture_output=True)
        except subprocess.CalledProcessError:
            print("⚠️  pytest 未安装，将逐个运行测试文件")
            return {"pytest_available": False}
        
        start_time = time.time()
        
        cmd = [sys.executable, "-m", "pytest", str(self.tests_dir)]
        if verbose:
            cmd.extend(["-v", "--tb=short"])
        
        # 添加报告生成参数
        report_file = self.reports_dir / "pytest_report.xml"
        cmd.extend(["--junitxml", str(report_file)])
        
        try:
            result = subprocess.run(
                cmd,
                cwd=self.project_root,
                capture_output=True,
                text=True,
                timeout=600  # 10分钟超时
            )
            
            end_time = time.time()
            duration = end_time - start_time
            
            print(f"pytest 完成 ({duration:.2f}s)")
            
            if result.returncode == 0:
                print("✅ 所有测试通过")
            else:
                print(f"❌ 部分测试失败 (退出码: {result.returncode})")
            
            return {
                "pytest_available": True,
                "success": result.returncode == 0,
                "duration": duration,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode,
                "report_file": str(report_file) if report_file.exists() else None
            }
            
        except subprocess.TimeoutExpired:
            print("⏰ pytest 执行超时")
            return {
                "pytest_available": True,
                "success": False,
                "duration": 600,
                "stdout": "",
                "stderr": "pytest 执行超时",
                "returncode": -1
            }
    
    def generate_coverage_report(self) -> Optional[Dict]:
        """生成测试覆盖率报告"""
        print("\n📊 生成覆盖率报告...")
        
        try:
            # 检查是否安装了 coverage
            subprocess.run([sys.executable, "-c", "import coverage"], 
                         check=True, capture_output=True)
        except subprocess.CalledProcessError:
            print("⚠️  coverage 未安装，跳过覆盖率报告")
            return None
        
        try:
            # 运行覆盖率测试
            cmd = [
                sys.executable, "-m", "coverage", "run", 
                "--source", "core,main", 
                "-m", "pytest", str(self.tests_dir)
            ]
            
            result = subprocess.run(
                cmd,
                cwd=self.project_root,
                capture_output=True,
                text=True,
                timeout=600
            )
            
            if result.returncode != 0:
                print("❌ 覆盖率测试失败")
                return None
            
            # 生成报告
            report_cmd = [sys.executable, "-m", "coverage", "report"]
            report_result = subprocess.run(
                report_cmd,
                cwd=self.project_root,
                capture_output=True,
                text=True
            )
            
            # 生成 HTML 报告
            html_dir = self.reports_dir / "coverage_html"
            html_cmd = [
                sys.executable, "-m", "coverage", "html", 
                "-d", str(html_dir)
            ]
            subprocess.run(html_cmd, cwd=self.project_root)
            
            print("✅ 覆盖率报告生成完成")
            print(f"   HTML 报告: {html_dir}/index.html")
            
            return {
                "success": True,
                "report": report_result.stdout,
                "html_dir": str(html_dir)
            }
            
        except subprocess.TimeoutExpired:
            print("⏰ 覆盖率测试超时")
            return None
        except Exception as e:
            print(f"💥 覆盖率测试异常: {e}")
            return None
    
    def save_test_report(self, results: List[Dict], pytest_result: Dict, coverage_result: Optional[Dict]):
        """保存测试报告"""
        report_data = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "summary": {
                "total_tests": len(results),
                "passed": sum(1 for r in results if r["success"]),
                "failed": sum(1 for r in results if not r["success"]),
                "total_duration": sum(r["duration"] for r in results)
            },
            "individual_tests": results,
            "pytest": pytest_result,
            "coverage": coverage_result
        }
        
        report_file = self.reports_dir / f"test_report_{int(time.time())}.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        print(f"\n📋 测试报告已保存: {report_file}")
        return report_file
    
    def run_all_tests(self, verbose: bool = False, use_pytest: bool = True, generate_coverage: bool = False):
        """运行所有测试"""
        print("🚀 Local AI Assistant 测试运行器")
        print("=" * 50)
        
        # 发现测试文件
        test_files = self.discover_test_files()
        if not test_files:
            print("❌ 没有找到测试文件")
            return False
        
        # 运行 pytest（如果可用且要求）
        pytest_result = {}
        if use_pytest:
            pytest_result = self.run_pytest(verbose)
        
        # 逐个运行测试（作为备份或详细分析）
        print(f"\n📋 逐个运行 {len(test_files)} 个测试文件:")
        individual_results = []
        
        for test_file in test_files:
            result = self.run_single_test(test_file, verbose)
            individual_results.append(result)
        
        # 生成覆盖率报告
        coverage_result = None
        if generate_coverage:
            coverage_result = self.generate_coverage_report()
        
        # 生成总结
        total_tests = len(individual_results)
        passed_tests = sum(1 for r in individual_results if r["success"])
        failed_tests = total_tests - passed_tests
        total_duration = sum(r["duration"] for r in individual_results)
        
        print("\n" + "=" * 50)
        print("📊 测试结果汇总:")
        print(f"总测试数: {total_tests}")
        print(f"通过: {passed_tests} ✅")
        print(f"失败: {failed_tests} ❌")
        print(f"总耗时: {total_duration:.2f}s")
        print(f"成功率: {passed_tests/total_tests*100:.1f}%")
        
        # 显示失败的测试
        if failed_tests > 0:
            print("\n❌ 失败的测试:")
            for result in individual_results:
                if not result["success"]:
                    print(f"   • {result['test_file']}: {result['stderr'][:100]}...")
        
        # 保存报告
        report_file = self.save_test_report(individual_results, pytest_result, coverage_result)
        
        success = failed_tests == 0
        if success:
            print("\n🎉 所有测试通过！")
        else:
            print(f"\n⚠️  {failed_tests} 个测试失败，请检查详细报告")
        
        return success

def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Local AI Assistant 测试运行器")
    parser.add_argument("--verbose", "-v", action="store_true", help="详细输出")
    parser.add_argument("--no-pytest", action="store_true", help="不使用 pytest")
    parser.add_argument("--coverage", "-c", action="store_true", help="生成覆盖率报告")
    parser.add_argument("--file", "-f", help="只运行指定的测试文件")
    
    args = parser.parse_args()
    
    runner = TestRunner()
    
    if args.file:
        # 运行单个测试文件
        test_file = runner.tests_dir / args.file
        if not test_file.exists():
            print(f"❌ 测试文件不存在: {test_file}")
            sys.exit(1)
        
        result = runner.run_single_test(test_file, args.verbose)
        success = result["success"]
    else:
        # 运行所有测试
        success = runner.run_all_tests(
            verbose=args.verbose,
            use_pytest=not args.no_pytest,
            generate_coverage=args.coverage
        )
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()