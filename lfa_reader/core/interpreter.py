"""结果判读模块"""

from typing import Dict, Any, List
from enum import Enum


class TestResult(Enum):
    """测试结果枚举"""
    POSITIVE = "positive"
    NEGATIVE = "negative"
    INVALID = "invalid"
    WEAK_POSITIVE = "weak_positive"


class ResultInterpreter:
    """结果判读器"""
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        初始化判读器
        
        Args:
            config: 配置字典
        """
        self.config = config or {}
        self.thresholds = self.config.get('thresholds', {})
    
    def interpret(self, detection_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        判读检测结果
        
        Args:
            detection_result: 线条检测结果
            
        Returns:
            判读结果字典
        """
        c_line = detection_result.get('c_line', {})
        t_line = detection_result.get('t_line', {})
        
        # 提取强度值
        c_line_intensity = c_line.get('intensity', 0.0)
        t_line_intensity = t_line.get('intensity', 0.0)
        
        c_line_detected = c_line.get('detected', False)
        t_line_detected = t_line.get('detected', False)
        
        # 获取阈值
        c_valid_threshold = self.thresholds.get('c_line_valid', 50)
        t_positive_threshold = self.thresholds.get('t_line_positive', 40)
        t_weak_threshold = self.thresholds.get('t_line_weak', 20)
        
        # 判读逻辑
        result, confidence, warnings = self._interpret_logic(
            c_line_detected, c_line_intensity, c_valid_threshold,
            t_line_detected, t_line_intensity, t_positive_threshold, t_weak_threshold
        )
        
        # 计算质量分数
        quality_score = self._calculate_quality_score(detection_result)
        
        return {
            'interpretation': result.value,
            'confidence': confidence,
            'c_line_intensity': c_line_intensity,
            't_line_intensity': t_line_intensity,
            'c_line_detected': c_line_detected,
            't_line_detected': t_line_detected,
            'quality_score': quality_score,
            'warnings': warnings,
            'details': {
                'c_line': c_line,
                't_line': t_line
            }
        }
    
    def _interpret_logic(self, c_detected: bool, c_intensity: float, c_threshold: float,
                        t_detected: bool, t_intensity: float, 
                        t_pos_threshold: float, t_weak_threshold: float) -> tuple:
        """
        核心判读逻辑
        
        Args:
            c_detected: C线是否检测到
            c_intensity: C线强度
            c_threshold: C线有效阈值
            t_detected: T线是否检测到
            t_intensity: T线强度
            t_pos_threshold: T线阳性阈值
            t_weak_threshold: T线弱阳性阈值
            
        Returns:
            (结果, 置信度, 警告列表)
        """
        warnings = []
        
        # 1. 检查C线（质控线）
        if not c_detected or c_intensity < c_threshold:
            # C线无效，整个测试无效
            confidence = 0.0 if not c_detected else min(0.5, c_intensity / c_threshold)
            warnings.append("C线（质控线）未检测到或强度不足，测试结果无效")
            return TestResult.INVALID, confidence, warnings
        
        # 2. C线有效，检查T线
        c_confidence = min(1.0, c_intensity / c_threshold)
        
        if not t_detected or t_intensity < t_weak_threshold:
            # T线未检测到或强度很低 -> 阴性
            confidence = c_confidence * 0.9
            if t_intensity > 0 and t_intensity < t_weak_threshold:
                warnings.append(f"T线强度较低 ({t_intensity:.1f})，但低于阈值，判读为阴性")
            return TestResult.NEGATIVE, confidence, warnings
        
        elif t_intensity >= t_pos_threshold:
            # T线强度明显 -> 阳性
            t_confidence = min(1.0, t_intensity / t_pos_threshold)
            confidence = (c_confidence + t_confidence) / 2
            return TestResult.POSITIVE, confidence, warnings
        
        else:
            # T线强度介于弱阳性和阳性之间 -> 弱阳性
            t_confidence = (t_intensity - t_weak_threshold) / (t_pos_threshold - t_weak_threshold)
            confidence = (c_confidence + t_confidence) / 2
            warnings.append(f"T线强度处于弱阳性范围 ({t_intensity:.1f})，建议重新测试确认")
            return TestResult.WEAK_POSITIVE, confidence, warnings
    
    def _calculate_quality_score(self, detection_result: Dict[str, Any]) -> float:
        """
        计算图像质量分数
        
        Args:
            detection_result: 检测结果
            
        Returns:
            质量分数 (0-1)
        """
        c_line = detection_result.get('c_line', {})
        t_line = detection_result.get('t_line', {})
        
        scores = []
        
        # C线质量
        if c_line.get('detected'):
            c_confidence = c_line.get('confidence', 0.0)
            c_continuity = c_line.get('continuity', 0.0)
            c_score = (c_confidence + c_continuity) / 2
            scores.append(c_score)
        
        # T线质量（如果存在）
        if t_line.get('detected'):
            t_confidence = t_line.get('confidence', 0.0)
            t_continuity = t_line.get('continuity', 0.0)
            t_score = (t_confidence + t_continuity) / 2
            scores.append(t_score)
        
        # 如果两条线都检测到，取平均值；否则只用C线
        if scores:
            return sum(scores) / len(scores)
        else:
            return 0.0
    
    def generate_report(self, interpretation_result: Dict[str, Any], 
                       metadata: Dict[str, Any] = None) -> str:
        """
        生成文本报告
        
        Args:
            interpretation_result: 判读结果
            metadata: 元数据
            
        Returns:
            报告文本
        """
        result = interpretation_result['interpretation']
        confidence = interpretation_result['confidence']
        c_intensity = interpretation_result['c_line_intensity']
        t_intensity = interpretation_result['t_line_intensity']
        quality = interpretation_result['quality_score']
        warnings = interpretation_result['warnings']
        
        # 结果描述
        result_descriptions = {
            'positive': '阳性 (Positive)',
            'negative': '阴性 (Negative)',
            'invalid': '无效 (Invalid)',
            'weak_positive': '弱阳性 (Weak Positive)'
        }
        
        report_lines = [
            "=" * 60,
            "胶体金层析检测结果报告",
            "=" * 60,
            "",
            f"检测结果: {result_descriptions.get(result, result.upper())}",
            f"置信度: {confidence:.2%}",
            f"质量分数: {quality:.2%}",
            "",
            "线条强度:",
            f"  C线（质控线）: {c_intensity:.2f}",
            f"  T线（测试线）: {t_intensity:.2f}",
            ""
        ]
        
        # 添加警告
        if warnings:
            report_lines.append("警告:")
            for warning in warnings:
                report_lines.append(f"  ⚠ {warning}")
            report_lines.append("")
        
        # 添加建议
        report_lines.append("建议:")
        if result == 'positive':
            report_lines.append("  ✓ 检测结果为阳性，请遵医嘱进行后续处理")
        elif result == 'negative':
            report_lines.append("  ✓ 检测结果为阴性")
            if quality < 0.7:
                report_lines.append("  ⚠ 图像质量较低，建议在更好的条件下重新测试")
        elif result == 'weak_positive':
            report_lines.append("  ⚠ 检测结果为弱阳性，强烈建议重新测试确认")
        else:  # invalid
            report_lines.append("  ✗ 测试无效，请使用新的试剂条重新测试")
            report_lines.append("  提示: 确保试剂条未过期，操作步骤正确")
        
        report_lines.append("")
        
        # 添加元数据
        if metadata:
            report_lines.append("技术信息:")
            for key, value in metadata.items():
                report_lines.append(f"  {key}: {value}")
        
        report_lines.append("=" * 60)
        
        return "\n".join(report_lines)
    
    def get_result_color(self, interpretation: str) -> tuple:
        """
        获取结果对应的颜色（用于可视化）
        
        Args:
            interpretation: 判读结果
            
        Returns:
            BGR颜色元组
        """
        color_map = {
            'positive': (0, 0, 255),      # 红色
            'negative': (0, 255, 0),      # 绿色
            'invalid': (128, 128, 128),   # 灰色
            'weak_positive': (0, 165, 255) # 橙色
        }
        return color_map.get(interpretation, (255, 255, 255))
