"""主分析器模块"""

import cv2
import numpy as np
import time
from typing import Dict, Any, Optional, Union
from pathlib import Path

from lfa_reader.utils.config import Config, get_default_config
from lfa_reader.utils.image_utils import load_image
from lfa_reader.core.preprocessor import ImagePreprocessor
from lfa_reader.core.detector import LineDetector
from lfa_reader.core.interpreter import ResultInterpreter


class LFAAnalyzer:
    """胶体金层析检测图片分析器"""
    
    def __init__(self, config: Optional[Union[Config, str]] = None):
        """
        初始化分析器
        
        Args:
            config: 配置对象或配置文件路径
        """
        if isinstance(config, str):
            self.config = Config(config)
        elif isinstance(config, Config):
            self.config = config
        else:
            self.config = get_default_config()
        
        # 初始化各模块
        self.preprocessor = ImagePreprocessor(self.config.config)
        self.detector = LineDetector(self.config.config)
        self.interpreter = ResultInterpreter(self.config.config)
    
    def analyze(self, image: Union[str, np.ndarray], 
                save_visualization: bool = False,
                output_path: Optional[str] = None) -> Dict[str, Any]:
        """
        分析图像
        
        Args:
            image: 图像路径或图像数组
            save_visualization: 是否保存可视化结果
            output_path: 可视化结果保存路径
            
        Returns:
            分析结果字典
        """
        start_time = time.time()
        
        # 加载图像
        if isinstance(image, str):
            img = load_image(image)
            image_source = image
        else:
            img = image
            image_source = "array"
        
        # 预处理
        preprocessed, preprocess_info = self.preprocessor.preprocess(img)
        
        # 提取试剂条区域
        strip_region, strip_info = self.preprocessor.extract_test_strip_region(preprocessed)
        
        # 检测线条
        detection_result = self.detector.detect_lines(strip_region)
        
        # 判读结果
        interpretation_result = self.interpreter.interpret(detection_result)
        
        # 计算处理时间
        processing_time = time.time() - start_time
        
        # 组装完整结果
        result = {
            **interpretation_result,
            'metadata': {
                'image_source': image_source,
                'image_size': img.shape[:2],
                'processing_time': processing_time,
                'preprocessing': preprocess_info,
                'strip_extraction': strip_info,
            }
        }
        
        # 保存可视化
        if save_visualization:
            self._save_visualization(strip_region, detection_result, 
                                    interpretation_result, output_path)
        
        return result
    
    def analyze_batch(self, image_paths: list, 
                     save_visualizations: bool = False,
                     output_dir: Optional[str] = None) -> list:
        """
        批量分析多张图像
        
        Args:
            image_paths: 图像路径列表
            save_visualizations: 是否保存可视化结果
            output_dir: 可视化结果保存目录
            
        Returns:
            分析结果列表
        """
        results = []
        
        for i, image_path in enumerate(image_paths):
            print(f"分析图像 {i+1}/{len(image_paths)}: {image_path}")
            
            try:
                # 确定输出路径
                if save_visualizations and output_dir:
                    filename = Path(image_path).stem
                    output_path = str(Path(output_dir) / f"{filename}_result.jpg")
                else:
                    output_path = None
                
                # 分析
                result = self.analyze(image_path, 
                                     save_visualization=save_visualizations,
                                     output_path=output_path)
                
                results.append({
                    'image_path': image_path,
                    'success': True,
                    'result': result
                })
                
            except Exception as e:
                print(f"  错误: {str(e)}")
                results.append({
                    'image_path': image_path,
                    'success': False,
                    'error': str(e)
                })
        
        return results
    
    def _save_visualization(self, strip_image: np.ndarray, 
                          detection_result: Dict[str, Any],
                          interpretation_result: Dict[str, Any],
                          output_path: Optional[str] = None) -> None:
        """
        保存可视化结果
        
        Args:
            strip_image: 试剂条图像
            detection_result: 检测结果
            interpretation_result: 判读结果
            output_path: 输出路径
        """
        # 创建可视化图像
        vis_image = self.detector.visualize_detection(strip_image, detection_result)
        
        # 添加结果文本
        result_text = interpretation_result['interpretation'].upper()
        confidence = interpretation_result['confidence']
        
        # 获取结果颜色
        color = self.interpreter.get_result_color(interpretation_result['interpretation'])
        
        # 在图像顶部添加结果
        h, w = vis_image.shape[:2]
        
        # 添加半透明背景
        overlay = vis_image.copy()
        cv2.rectangle(overlay, (0, 0), (w, 100), (255, 255, 255), -1)
        vis_image = cv2.addWeighted(vis_image, 0.7, overlay, 0.3, 0)
        
        # 添加文本
        cv2.putText(vis_image, f"Result: {result_text}", (10, 40),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.2, color, 3)
        cv2.putText(vis_image, f"Confidence: {confidence:.1%}", (10, 80),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
        
        # 保存
        if output_path:
            cv2.imwrite(output_path, vis_image)
            print(f"  可视化结果已保存至: {output_path}")
        else:
            cv2.imwrite("lfa_result.jpg", vis_image)
            print("  可视化结果已保存至: lfa_result.jpg")
    
    def generate_report(self, result: Dict[str, Any]) -> str:
        """
        生成分析报告
        
        Args:
            result: 分析结果
            
        Returns:
            报告文本
        """
        return self.interpreter.generate_report(result, result.get('metadata'))
    
    def set_threshold(self, threshold_name: str, value: float) -> None:
        """
        设置阈值
        
        Args:
            threshold_name: 阈值名称
            value: 阈值
        """
        self.config.set(f'thresholds.{threshold_name}', value)
        # 更新解释器配置
        self.interpreter = ResultInterpreter(self.config.config)
    
    def get_threshold(self, threshold_name: str) -> float:
        """
        获取阈值
        
        Args:
            threshold_name: 阈值名称
            
        Returns:
            阈值
        """
        return self.config.get(f'thresholds.{threshold_name}')
