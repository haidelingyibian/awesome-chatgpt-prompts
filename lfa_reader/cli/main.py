"""命令行接口主程序"""

import argparse
import json
import sys
from pathlib import Path
from typing import List

from lfa_reader import LFAAnalyzer


def analyze_single(args):
    """分析单张图像"""
    analyzer = LFAAnalyzer(args.config if args.config else None)
    
    print(f"正在分析图像: {args.image}")
    
    try:
        result = analyzer.analyze(
            args.image,
            save_visualization=args.visualize,
            output_path=args.output if args.output else None
        )
        
        # 生成报告
        if args.verbose:
            report = analyzer.generate_report(result)
            print("\n" + report)
        else:
            print(f"\n检测结果: {result['interpretation'].upper()}")
            print(f"置信度: {result['confidence']:.2%}")
            print(f"C线强度: {result['c_line_intensity']:.2f}")
            print(f"T线强度: {result['t_line_intensity']:.2f}")
        
        # 保存JSON结果
        if args.json:
            output_path = args.json
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            print(f"\nJSON结果已保存至: {output_path}")
        
        # 根据结果返回退出码
        if result['interpretation'] == 'positive':
            return 1
        elif result['interpretation'] == 'negative':
            return 0
        else:
            return 2
        
    except Exception as e:
        print(f"错误: {str(e)}", file=sys.stderr)
        return 3


def analyze_batch(args):
    """批量分析图像"""
    analyzer = LFAAnalyzer(args.config if args.config else None)
    
    # 获取图像列表
    input_path = Path(args.directory)
    if not input_path.exists():
        print(f"错误: 目录不存在: {args.directory}", file=sys.stderr)
        return 1
    
    # 支持的图像格式
    image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif'}
    image_paths = [
        str(p) for p in input_path.iterdir()
        if p.suffix.lower() in image_extensions
    ]
    
    if not image_paths:
        print(f"错误: 在目录中未找到图像文件", file=sys.stderr)
        return 1
    
    print(f"找到 {len(image_paths)} 张图像")
    
    # 创建输出目录
    if args.output_dir:
        output_dir = Path(args.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
    else:
        output_dir = input_path / "results"
        output_dir.mkdir(exist_ok=True)
    
    # 批量分析
    results = analyzer.analyze_batch(
        image_paths,
        save_visualizations=args.visualize,
        output_dir=str(output_dir) if args.visualize else None
    )
    
    # 统计结果
    success_count = sum(1 for r in results if r['success'])
    positive_count = sum(
        1 for r in results 
        if r['success'] and r['result']['interpretation'] == 'positive'
    )
    negative_count = sum(
        1 for r in results 
        if r['success'] and r['result']['interpretation'] == 'negative'
    )
    invalid_count = sum(
        1 for r in results 
        if r['success'] and r['result']['interpretation'] == 'invalid'
    )
    
    print("\n" + "=" * 60)
    print("批量分析完成")
    print("=" * 60)
    print(f"总计: {len(results)} 张图像")
    print(f"成功: {success_count} 张")
    print(f"失败: {len(results) - success_count} 张")
    print(f"\n结果统计:")
    print(f"  阳性: {positive_count}")
    print(f"  阴性: {negative_count}")
    print(f"  无效: {invalid_count}")
    
    # 保存CSV报告
    if args.csv:
        save_csv_report(results, args.csv)
        print(f"\nCSV报告已保存至: {args.csv}")
    
    # 保存JSON报告
    if args.json:
        with open(args.json, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"JSON报告已保存至: {args.json}")
    
    return 0


def save_csv_report(results: List[dict], output_path: str):
    """保存CSV报告"""
    import csv
    
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        
        # 写入表头
        writer.writerow([
            '图像路径', '状态', '检测结果', '置信度', 
            'C线强度', 'T线强度', '质量分数', '警告', '错误信息'
        ])
        
        # 写入数据
        for r in results:
            if r['success']:
                result = r['result']
                warnings = '; '.join(result.get('warnings', []))
                writer.writerow([
                    r['image_path'],
                    '成功',
                    result['interpretation'],
                    f"{result['confidence']:.4f}",
                    f"{result['c_line_intensity']:.2f}",
                    f"{result['t_line_intensity']:.2f}",
                    f"{result['quality_score']:.4f}",
                    warnings,
                    ''
                ])
            else:
                writer.writerow([
                    r['image_path'],
                    '失败',
                    '',
                    '',
                    '',
                    '',
                    '',
                    '',
                    r.get('error', '')
                ])


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description='胶体金层析检测图片判读工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 分析单张图像
  python -m lfa_reader.cli analyze image.jpg
  
  # 分析并保存可视化结果
  python -m lfa_reader.cli analyze image.jpg -v -o result.jpg
  
  # 批量分析目录中的所有图像
  python -m lfa_reader.cli batch ./images/ --csv report.csv
  
  # 使用自定义配置
  python -m lfa_reader.cli analyze image.jpg -c config.yaml
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='命令')
    
    # analyze 命令
    analyze_parser = subparsers.add_parser('analyze', help='分析单张图像')
    analyze_parser.add_argument('image', help='图像路径')
    analyze_parser.add_argument('-c', '--config', help='配置文件路径')
    analyze_parser.add_argument('-v', '--visualize', action='store_true',
                               help='保存可视化结果')
    analyze_parser.add_argument('-o', '--output', help='可视化结果输出路径')
    analyze_parser.add_argument('--json', help='保存JSON结果到文件')
    analyze_parser.add_argument('--verbose', action='store_true',
                               help='显示详细报告')
    
    # batch 命令
    batch_parser = subparsers.add_parser('batch', help='批量分析图像')
    batch_parser.add_argument('directory', help='图像目录路径')
    batch_parser.add_argument('-c', '--config', help='配置文件路径')
    batch_parser.add_argument('-v', '--visualize', action='store_true',
                             help='保存可视化结果')
    batch_parser.add_argument('-o', '--output-dir', help='结果输出目录')
    batch_parser.add_argument('--csv', help='保存CSV报告到文件')
    batch_parser.add_argument('--json', help='保存JSON报告到文件')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    if args.command == 'analyze':
        return analyze_single(args)
    elif args.command == 'batch':
        return analyze_batch(args)
    else:
        parser.print_help()
        return 1


if __name__ == '__main__':
    sys.exit(main())
