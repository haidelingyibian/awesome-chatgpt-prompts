"""线条检测模块"""

import cv2
import numpy as np
from typing import Dict, List, Tuple, Any, Optional
from scipy import signal


class LineDetector:
    """检测线条（T线和C线）"""
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        初始化检测器
        
        Args:
            config: 配置字典
        """
        self.config = config or {}
        self.detection_config = self.config.get('detection', {})
        self.color_config = self.config.get('colors', {})
    
    def detect_lines(self, image: np.ndarray) -> Dict[str, Any]:
        """
        检测T线和C线
        
        Args:
            image: 试剂条图像
            
        Returns:
            检测结果字典
        """
        h, w = image.shape[:2]
        
        # 提取颜色通道（红色通道，因为大多数胶体金显色为红色）
        color_channel = self._extract_target_color_channel(image)
        
        # 计算垂直投影（沿y轴求和）
        vertical_profile = np.sum(color_channel, axis=0)
        
        # 平滑投影曲线
        smoothed_profile = self._smooth_profile(vertical_profile)
        
        # 反转（峰值对应线条）
        inverted_profile = np.max(smoothed_profile) - smoothed_profile
        
        # 检测峰值
        peaks = self._find_peaks(inverted_profile)
        
        # 识别C线和T线
        c_line_pos = self.detection_config.get('c_line_position', 0.3)
        t_line_pos = self.detection_config.get('t_line_position', 0.7)
        
        c_line_info = self._identify_line(peaks, inverted_profile, w, c_line_pos, 'C')
        t_line_info = self._identify_line(peaks, inverted_profile, w, t_line_pos, 'T')
        
        # 提取线条区域的详细信息
        if c_line_info['detected']:
            c_line_info.update(self._analyze_line_region(image, c_line_info['x_position'], h, w))
        
        if t_line_info['detected']:
            t_line_info.update(self._analyze_line_region(image, t_line_info['x_position'], h, w))
        
        return {
            'c_line': c_line_info,
            't_line': t_line_info,
            'profile': smoothed_profile.tolist(),
            'peaks': peaks.tolist() if len(peaks) > 0 else []
        }
    
    def _extract_target_color_channel(self, image: np.ndarray) -> np.ndarray:
        """
        提取目标颜色通道
        
        Args:
            image: 输入图像
            
        Returns:
            颜色通道图像
        """
        target_color = self.color_config.get('target_color', 'red')
        
        if target_color == 'red':
            # 红色：使用红色通道减去绿色和蓝色
            b, g, r = cv2.split(image)
            red_enhanced = cv2.subtract(r, cv2.addWeighted(g, 0.5, b, 0.5, 0))
            return red_enhanced
        elif target_color == 'blue':
            b, g, r = cv2.split(image)
            blue_enhanced = cv2.subtract(b, cv2.addWeighted(g, 0.5, r, 0.5, 0))
            return blue_enhanced
        elif target_color == 'purple':
            # 紫色：红色和蓝色的组合
            b, g, r = cv2.split(image)
            purple_enhanced = cv2.addWeighted(r, 0.5, b, 0.5, 0)
            purple_enhanced = cv2.subtract(purple_enhanced, g)
            return purple_enhanced
        else:
            # 默认使用灰度
            return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    def _smooth_profile(self, profile: np.ndarray, window_size: int = 11) -> np.ndarray:
        """
        平滑投影曲线
        
        Args:
            profile: 投影曲线
            window_size: 窗口大小
            
        Returns:
            平滑后的曲线
        """
        # 使用Savitzky-Golay滤波器平滑
        if len(profile) > window_size:
            return signal.savgol_filter(profile, window_size, 3)
        else:
            return profile
    
    def _find_peaks(self, profile: np.ndarray, min_distance: int = 20) -> np.ndarray:
        """
        在投影曲线中找峰值
        
        Args:
            profile: 投影曲线
            min_distance: 峰值之间的最小距离
            
        Returns:
            峰值位置数组
        """
        peaks, properties = signal.find_peaks(profile, 
                                              distance=min_distance,
                                              prominence=np.std(profile) * 0.5)
        
        # 按峰值强度排序
        if len(peaks) > 0:
            peak_heights = profile[peaks]
            sorted_indices = np.argsort(peak_heights)[::-1]
            peaks = peaks[sorted_indices]
        
        return peaks
    
    def _identify_line(self, peaks: np.ndarray, profile: np.ndarray, 
                      width: int, expected_position: float, line_name: str) -> Dict[str, Any]:
        """
        识别特定线条（C线或T线）
        
        Args:
            peaks: 峰值位置数组
            profile: 投影曲线
            width: 图像宽度
            expected_position: 期望位置（0-1之间）
            line_name: 线条名称
            
        Returns:
            线条信息字典
        """
        expected_x = int(width * expected_position)
        tolerance = int(width * 0.2)  # 20%的容差
        
        # 在期望位置附近找峰值
        valid_peaks = peaks[(peaks >= expected_x - tolerance) & 
                           (peaks <= expected_x + tolerance)]
        
        if len(valid_peaks) == 0:
            return {
                'name': line_name,
                'detected': False,
                'x_position': expected_x,
                'intensity': 0.0,
                'confidence': 0.0
            }
        
        # 选择最接近期望位置的峰值
        distances = np.abs(valid_peaks - expected_x)
        closest_peak_idx = np.argmin(distances)
        peak_x = valid_peaks[closest_peak_idx]
        
        # 计算强度
        intensity = float(profile[peak_x])
        
        # 计算置信度（基于强度和位置）
        max_intensity = np.max(profile)
        intensity_score = intensity / max_intensity if max_intensity > 0 else 0
        position_score = 1.0 - (distances[closest_peak_idx] / tolerance)
        confidence = (intensity_score + position_score) / 2
        
        return {
            'name': line_name,
            'detected': True,
            'x_position': int(peak_x),
            'intensity': intensity,
            'confidence': float(confidence)
        }
    
    def _analyze_line_region(self, image: np.ndarray, x_pos: int, 
                            height: int, width: int) -> Dict[str, Any]:
        """
        分析线条区域的详细信息
        
        Args:
            image: 输入图像
            x_pos: 线条x位置
            height: 图像高度
            width: 图像宽度
            
        Returns:
            区域分析结果
        """
        line_width = self.detection_config.get('line_width', 0.1)
        half_width = int(width * line_width / 2)
        
        # 确保不越界
        x_start = max(0, x_pos - half_width)
        x_end = min(width, x_pos + half_width)
        
        # 提取线条区域
        line_region = image[:, x_start:x_end]
        
        # 转换为灰度
        if len(line_region.shape) == 3:
            gray_region = cv2.cvtColor(line_region, cv2.COLOR_BGR2GRAY)
        else:
            gray_region = line_region
        
        # 计算统计信息
        mean_intensity = float(np.mean(gray_region))
        max_intensity = float(np.max(gray_region))
        min_intensity = float(np.min(gray_region))
        std_intensity = float(np.std(gray_region))
        
        # 计算线条的垂直连续性
        vertical_profile = np.mean(gray_region, axis=1)
        continuity = self._calculate_continuity(vertical_profile)
        
        return {
            'mean_intensity': mean_intensity,
            'max_intensity': max_intensity,
            'min_intensity': min_intensity,
            'std_intensity': std_intensity,
            'continuity': continuity,
            'bbox': (x_start, 0, x_end - x_start, height)
        }
    
    def _calculate_continuity(self, profile: np.ndarray) -> float:
        """
        计算线条的连续性
        
        Args:
            profile: 垂直投影
            
        Returns:
            连续性分数 (0-1)
        """
        if len(profile) == 0:
            return 0.0
        
        # 计算高于平均值的点的比例
        mean_val = np.mean(profile)
        std_val = np.std(profile)
        threshold = mean_val + std_val * 0.5
        
        above_threshold = np.sum(profile > threshold)
        continuity = above_threshold / len(profile)
        
        return float(continuity)
    
    def visualize_detection(self, image: np.ndarray, 
                           detection_result: Dict[str, Any]) -> np.ndarray:
        """
        可视化检测结果
        
        Args:
            image: 原始图像
            detection_result: 检测结果
            
        Returns:
            标注后的图像
        """
        result_image = image.copy()
        h, w = result_image.shape[:2]
        
        # 绘制C线
        c_line = detection_result['c_line']
        if c_line['detected']:
            x = c_line['x_position']
            cv2.line(result_image, (x, 0), (x, h), (0, 255, 0), 2)
            cv2.putText(result_image, f"C: {c_line['intensity']:.1f}", 
                       (x + 5, 30), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.7, (0, 255, 0), 2)
        
        # 绘制T线
        t_line = detection_result['t_line']
        if t_line['detected']:
            x = t_line['x_position']
            cv2.line(result_image, (x, 0), (x, h), (255, 0, 0), 2)
            cv2.putText(result_image, f"T: {t_line['intensity']:.1f}", 
                       (x + 5, 60), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.7, (255, 0, 0), 2)
        
        return result_image
