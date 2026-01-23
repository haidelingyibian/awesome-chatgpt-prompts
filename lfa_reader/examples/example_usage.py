"""使用示例"""

import cv2
import numpy as np
from lfa_reader import LFAAnalyzer


def create_example_image():
    """创建示例图像（模拟试剂条）"""
    # 创建白色背景
    image = np.ones((300, 800, 3), dtype=np.uint8) * 255
    
    # 添加试剂条背景（浅灰色）
    cv2.rectangle(image, (100, 75), (700, 225), (230, 230, 230), -1)
    
    # 添加C线（红色，位置约30%）
    c_x = int(100 + 600 * 0.3)
    cv2.rectangle(image, (c_x-8, 85), (c_x+8, 215), (50, 50, 220), -1)
    
    # 添加T线（红色，位置约70%）
    t_x = int(100 + 600 * 0.7)
    cv2.rectangle(image, (t_x-8, 85), (t_x+8, 215), (60, 60, 200), -1)
    
    # 添加一些噪声
    noise = np.random.normal(0, 5, image.shape).astype(np.uint8)
    image = cv2.add(image, noise)
    
    return image


def example_basic_analysis():
    """基本分析示例"""
    print("=" * 60)
    print("示例 1: 基本图像分析")
    print("=" * 60)
    
    # 创建分析器
    analyzer = LFAAnalyzer()
    
    # 创建或加载图像
    image = create_example_image()
    cv2.imwrite("example_test_strip.jpg", image)
    print("已创建示例图像: example_test_strip.jpg")
    
    # 分析图像
    result = analyzer.analyze(
        image,
        save_visualization=True,
        output_path="example_result.jpg"
    )
    
    # 打印结果
    print(f"\n检测结果: {result['interpretation'].upper()}")
    print(f"置信度: {result['confidence']:.2%}")
    print(f"C线强度: {result['c_line_intensity']:.2f}")
    print(f"T线强度: {result['t_line_intensity']:.2f}")
    print(f"质量分数: {result['quality_score']:.2%}")
    
    if result['warnings']:
        print("\n警告:")
        for warning in result['warnings']:
            print(f"  - {warning}")
    
    print("\n可视化结果已保存至: example_result.jpg")


def example_custom_thresholds():
    """自定义阈值示例"""
    print("\n" + "=" * 60)
    print("示例 2: 使用自定义阈值")
    print("=" * 60)
    
    # 创建分析器
    analyzer = LFAAnalyzer()
    
    # 设置自定义阈值
    analyzer.set_threshold('c_line_valid', 60)
    analyzer.set_threshold('t_line_positive', 50)
    
    print(f"C线有效阈值: {analyzer.get_threshold('c_line_valid')}")
    print(f"T线阳性阈值: {analyzer.get_threshold('t_line_positive')}")
    
    # 分析图像
    image = create_example_image()
    result = analyzer.analyze(image)
    
    print(f"\n检测结果: {result['interpretation'].upper()}")


def example_with_report():
    """生成报告示例"""
    print("\n" + "=" * 60)
    print("示例 3: 生成详细报告")
    print("=" * 60)
    
    # 创建分析器
    analyzer = LFAAnalyzer()
    
    # 分析图像
    image = create_example_image()
    result = analyzer.analyze(image)
    
    # 生成报告
    report = analyzer.generate_report(result)
    print("\n" + report)
    
    # 保存报告到文件
    with open("example_report.txt", "w", encoding="utf-8") as f:
        f.write(report)
    print("\n报告已保存至: example_report.txt")


def example_batch_analysis():
    """批量分析示例"""
    print("\n" + "=" * 60)
    print("示例 4: 批量分析多张图像")
    print("=" * 60)
    
    # 创建多张示例图像
    import os
    os.makedirs("example_images", exist_ok=True)
    
    image_paths = []
    for i in range(3):
        image = create_example_image()
        # 添加一些变化
        if i == 1:
            # 第二张图像：阴性（去掉T线）
            image[85:215, 520:536] = (230, 230, 230)
        elif i == 2:
            # 第三张图像：无效（去掉C线）
            image[85:215, 280:296] = (230, 230, 230)
        
        path = f"example_images/test_{i+1}.jpg"
        cv2.imwrite(path, image)
        image_paths.append(path)
    
    print(f"已创建 {len(image_paths)} 张示例图像")
    
    # 批量分析
    analyzer = LFAAnalyzer()
    results = analyzer.analyze_batch(
        image_paths,
        save_visualizations=True,
        output_dir="example_results"
    )
    
    # 统计结果
    print("\n批量分析结果:")
    for i, r in enumerate(results):
        if r['success']:
            result = r['result']
            print(f"  图像 {i+1}: {result['interpretation'].upper()} "
                  f"(置信度: {result['confidence']:.2%})")
        else:
            print(f"  图像 {i+1}: 分析失败 - {r['error']}")


def example_with_config_file():
    """使用配置文件示例"""
    print("\n" + "=" * 60)
    print("示例 5: 使用配置文件")
    print("=" * 60)
    
    # 使用配置文件创建分析器
    analyzer = LFAAnalyzer(config="config.yaml")
    
    # 分析图像
    image = create_example_image()
    result = analyzer.analyze(image)
    
    print(f"检测结果: {result['interpretation'].upper()}")
    print(f"使用的配置: config.yaml")


def main():
    """运行所有示例"""
    print("\n" + "=" * 60)
    print("胶体金层析检测图片判读软件 - 使用示例")
    print("=" * 60 + "\n")
    
    try:
        example_basic_analysis()
        example_custom_thresholds()
        example_with_report()
        example_batch_analysis()
        
        # 只有当config.yaml存在时才运行这个示例
        import os
        if os.path.exists("config.yaml"):
            example_with_config_file()
        
        print("\n" + "=" * 60)
        print("所有示例运行完成！")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n错误: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
