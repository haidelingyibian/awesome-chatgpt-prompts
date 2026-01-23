"""图像预处理模块"""

import cv2
import numpy as np
from typing import Tuple, Dict, Any
from lfa_reader.utils.image_utils import (
    resize_image, denoise_image, enhance_contrast,
    calculate_brightness, calculate_contrast
)


class ImagePreprocessor:
    """图像预处理器"""
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        初始化预处理器
        
        Args:
            config: 配置字典
        """
        self.config = config or {}
        self.preprocessing_config = self.config.get('preprocessing', {})
    
    def preprocess(self, image: np.ndarray) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        预处理图像
        
        Args:
            image: 输入图像
            
        Returns:
            (处理后的图像, 处理信息字典)
        """
        info = {
            'original_size': image.shape[:2],
            'brightness': calculate_brightness(image),
            'contrast': calculate_contrast(image),
        }
        
        processed = image.copy()
        
        # 调整大小
        target_width = self.preprocessing_config.get('resize_width', 800)
        if target_width:
            processed = resize_image(processed, width=target_width)
            info['resized'] = True
            info['new_size'] = processed.shape[:2]
        
        # 旋转校正
        if self.preprocessing_config.get('rotation_correction', True):
            angle = self._detect_rotation_angle(processed)
            if abs(angle) > 1.0:
                processed = self._rotate_and_crop(processed, angle)
                info['rotation_corrected'] = True
                info['rotation_angle'] = angle
        
        # 降噪
        if self.preprocessing_config.get('denoise', True):
            processed = denoise_image(processed, strength=10)
            info['denoised'] = True
        
        # 对比度增强
        if self.preprocessing_config.get('contrast_enhance', True):
            processed = enhance_contrast(processed)
            info['contrast_enhanced'] = True
        
        # 颜色校正
        processed = self._color_correction(processed)
        info['color_corrected'] = True
        
        return processed, info
    
    def _detect_rotation_angle(self, image: np.ndarray) -> float:
        """
        检测图像旋转角度
        
        Args:
            image: 输入图像
            
        Returns:
            旋转角度（度）
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # 边缘检测
        edges = cv2.Canny(gray, 50, 150, apertureSize=3)
        
        # 霍夫直线检测
        lines = cv2.HoughLines(edges, 1, np.pi / 180, 100)
        
        if lines is None or len(lines) == 0:
            return 0.0
        
        # 计算主要角度
        angles = []
        for rho, theta in lines[:, 0]:
            angle = np.degrees(theta) - 90
            # 只考虑接近水平或垂直的线
            if abs(angle) < 45:
                angles.append(angle)
        
        if not angles:
            return 0.0
        
        # 返回中值角度
        return float(np.median(angles))
    
    def _rotate_and_crop(self, image: np.ndarray, angle: float) -> np.ndarray:
        """
        旋转并裁剪图像
        
        Args:
            image: 输入图像
            angle: 旋转角度
            
        Returns:
            旋转后的图像
        """
        h, w = image.shape[:2]
        center = (w // 2, h // 2)
        
        # 计算旋转矩阵
        matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        
        # 旋转图像
        rotated = cv2.warpAffine(image, matrix, (w, h),
                                 flags=cv2.INTER_LINEAR,
                                 borderMode=cv2.BORDER_CONSTANT,
                                 borderValue=(255, 255, 255))
        
        return rotated
    
    def _color_correction(self, image: np.ndarray) -> np.ndarray:
        """
        颜色校正
        
        Args:
            image: 输入图像
            
        Returns:
            校正后的图像
        """
        # 白平衡调整
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        # 对L通道进行直方图均衡化
        l = cv2.equalizeHist(l)
        
        # 合并通道
        balanced = cv2.merge([l, a, b])
        corrected = cv2.cvtColor(balanced, cv2.COLOR_LAB2BGR)
        
        return corrected
    
    def extract_test_strip_region(self, image: np.ndarray) -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        提取试剂条区域
        
        Args:
            image: 输入图像
            
        Returns:
            (试剂条区域图像, 区域信息)
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # 二值化
        _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # 反转（假设试剂条比背景暗）
        binary_inv = cv2.bitwise_not(binary)
        
        # 形态学操作
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
        morph = cv2.morphologyEx(binary_inv, cv2.MORPH_CLOSE, kernel, iterations=3)
        
        # 查找轮廓
        contours, _ = cv2.findContours(morph, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            # 如果没有找到轮廓，返回整个图像
            h, w = image.shape[:2]
            return image, {
                'found': False,
                'bbox': (0, 0, w, h),
                'confidence': 0.0
            }
        
        # 找到最大的矩形轮廓（假设是试剂条）
        largest_contour = max(contours, key=cv2.contourArea)
        x, y, w, h = cv2.boundingRect(largest_contour)
        
        # 扩展边界（增加一些边距）
        margin = 10
        x = max(0, x - margin)
        y = max(0, y - margin)
        w = min(image.shape[1] - x, w + 2 * margin)
        h = min(image.shape[0] - y, h + 2 * margin)
        
        # 提取区域
        strip_region = image[y:y+h, x:x+w]
        
        # 计算置信度
        area_ratio = (w * h) / (image.shape[0] * image.shape[1])
        aspect_ratio = w / h if h > 0 else 0
        
        # 试剂条通常是横向的长条形
        confidence = 0.0
        if 2 < aspect_ratio < 8 and 0.1 < area_ratio < 0.8:
            confidence = min(1.0, area_ratio * 2)
        
        info = {
            'found': True,
            'bbox': (x, y, w, h),
            'area_ratio': area_ratio,
            'aspect_ratio': aspect_ratio,
            'confidence': confidence
        }
        
        return strip_region, info
