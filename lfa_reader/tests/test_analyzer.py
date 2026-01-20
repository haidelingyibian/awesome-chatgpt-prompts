"""分析器测试"""

import unittest
import numpy as np
import cv2
from lfa_reader import LFAAnalyzer


class TestLFAAnalyzer(unittest.TestCase):
    """测试LFAAnalyzer类"""
    
    def setUp(self):
        """测试初始化"""
        self.analyzer = LFAAnalyzer()
    
    def test_analyzer_initialization(self):
        """测试分析器初始化"""
        self.assertIsNotNone(self.analyzer)
        self.assertIsNotNone(self.analyzer.preprocessor)
        self.assertIsNotNone(self.analyzer.detector)
        self.assertIsNotNone(self.analyzer.interpreter)
    
    def test_analyze_with_synthetic_image(self):
        """测试分析合成图像"""
        # 创建一个简单的合成图像（模拟试剂条）
        image = self._create_synthetic_test_strip()
        
        # 分析图像
        result = self.analyzer.analyze(image)
        
        # 检查结果结构
        self.assertIn('interpretation', result)
        self.assertIn('confidence', result)
        self.assertIn('c_line_intensity', result)
        self.assertIn('t_line_intensity', result)
        self.assertIn('metadata', result)
    
    def test_threshold_management(self):
        """测试阈值管理"""
        # 设置阈值
        self.analyzer.set_threshold('c_line_valid', 60.0)
        
        # 获取阈值
        threshold = self.analyzer.get_threshold('c_line_valid')
        
        self.assertEqual(threshold, 60.0)
    
    def test_generate_report(self):
        """测试报告生成"""
        # 创建一个简单的结果
        result = {
            'interpretation': 'positive',
            'confidence': 0.85,
            'c_line_intensity': 120.0,
            't_line_intensity': 80.0,
            'c_line_detected': True,
            't_line_detected': True,
            'quality_score': 0.9,
            'warnings': [],
            'metadata': {}
        }
        
        # 生成报告
        report = self.analyzer.generate_report(result)
        
        # 检查报告内容
        self.assertIsInstance(report, str)
        self.assertIn('positive', report.lower())
        self.assertIn('85', report)
    
    def _create_synthetic_test_strip(self):
        """创建合成试剂条图像"""
        # 创建白色背景
        image = np.ones((200, 600, 3), dtype=np.uint8) * 255
        
        # 添加试剂条背景（浅灰色）
        cv2.rectangle(image, (50, 50), (550, 150), (230, 230, 230), -1)
        
        # 添加C线（红色，位置约30%）
        c_x = int(50 + 500 * 0.3)
        cv2.rectangle(image, (c_x-5, 60), (c_x+5, 140), (0, 0, 200), -1)
        
        # 添加T线（红色，位置约70%）
        t_x = int(50 + 500 * 0.7)
        cv2.rectangle(image, (t_x-5, 60), (t_x+5, 140), (0, 0, 180), -1)
        
        return image


class TestResultInterpretation(unittest.TestCase):
    """测试结果判读"""
    
    def setUp(self):
        """测试初始化"""
        self.analyzer = LFAAnalyzer()
    
    def test_positive_result(self):
        """测试阳性结果"""
        detection_result = {
            'c_line': {
                'detected': True,
                'intensity': 120.0,
                'confidence': 0.9
            },
            't_line': {
                'detected': True,
                'intensity': 80.0,
                'confidence': 0.85
            }
        }
        
        result = self.analyzer.interpreter.interpret(detection_result)
        
        self.assertEqual(result['interpretation'], 'positive')
        self.assertTrue(result['c_line_detected'])
        self.assertTrue(result['t_line_detected'])
    
    def test_negative_result(self):
        """测试阴性结果"""
        detection_result = {
            'c_line': {
                'detected': True,
                'intensity': 120.0,
                'confidence': 0.9
            },
            't_line': {
                'detected': False,
                'intensity': 5.0,
                'confidence': 0.1
            }
        }
        
        result = self.analyzer.interpreter.interpret(detection_result)
        
        self.assertEqual(result['interpretation'], 'negative')
        self.assertTrue(result['c_line_detected'])
    
    def test_invalid_result(self):
        """测试无效结果"""
        detection_result = {
            'c_line': {
                'detected': False,
                'intensity': 20.0,
                'confidence': 0.2
            },
            't_line': {
                'detected': False,
                'intensity': 5.0,
                'confidence': 0.1
            }
        }
        
        result = self.analyzer.interpreter.interpret(detection_result)
        
        self.assertEqual(result['interpretation'], 'invalid')
        self.assertGreater(len(result['warnings']), 0)


if __name__ == '__main__':
    unittest.main()
