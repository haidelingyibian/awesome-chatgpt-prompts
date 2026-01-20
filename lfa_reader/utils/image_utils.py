"""图像处理工具函数"""

import cv2
import numpy as np
from typing import Tuple, Optional
from PIL import Image


def load_image(image_path: str) -> np.ndarray:
    """
    加载图像
    
    Args:
        image_path: 图像路径
        
    Returns:
        图像数组 (BGR格式)
    """
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError(f"无法加载图像: {image_path}")
    return image


def resize_image(image: np.ndarray, width: int = None, height: int = None) -> np.ndarray:
    """
    调整图像大小
    
    Args:
        image: 输入图像
        width: 目标宽度
        height: 目标高度
        
    Returns:
        调整后的图像
    """
    h, w = image.shape[:2]
    
    if width and height:
        return cv2.resize(image, (width, height))
    elif width:
        ratio = width / w
        new_height = int(h * ratio)
        return cv2.resize(image, (width, new_height))
    elif height:
        ratio = height / h
        new_width = int(w * ratio)
        return cv2.resize(image, (new_width, height))
    
    return image


def rotate_image(image: np.ndarray, angle: float) -> np.ndarray:
    """
    旋转图像
    
    Args:
        image: 输入图像
        angle: 旋转角度（度）
        
    Returns:
        旋转后的图像
    """
    h, w = image.shape[:2]
    center = (w // 2, h // 2)
    
    matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
    rotated = cv2.warpAffine(image, matrix, (w, h), 
                             flags=cv2.INTER_LINEAR,
                             borderMode=cv2.BORDER_CONSTANT,
                             borderValue=(255, 255, 255))
    
    return rotated


def crop_roi(image: np.ndarray, x: int, y: int, width: int, height: int) -> np.ndarray:
    """
    裁剪感兴趣区域
    
    Args:
        image: 输入图像
        x: 左上角x坐标
        y: 左上角y坐标
        width: 宽度
        height: 高度
        
    Returns:
        裁剪后的图像
    """
    return image[y:y+height, x:x+width]


def calculate_brightness(image: np.ndarray) -> float:
    """
    计算图像亮度
    
    Args:
        image: 输入图像
        
    Returns:
        平均亮度值 (0-255)
    """
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
    
    return float(np.mean(gray))


def calculate_contrast(image: np.ndarray) -> float:
    """
    计算图像对比度
    
    Args:
        image: 输入图像
        
    Returns:
        对比度值
    """
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
    
    return float(np.std(gray))


def enhance_contrast(image: np.ndarray, clip_limit: float = 2.0, 
                     tile_grid_size: Tuple[int, int] = (8, 8)) -> np.ndarray:
    """
    增强图像对比度（CLAHE）
    
    Args:
        image: 输入图像
        clip_limit: 对比度限制
        tile_grid_size: 网格大小
        
    Returns:
        增强后的图像
    """
    if len(image.shape) == 3:
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=tile_grid_size)
        l = clahe.apply(l)
        
        enhanced = cv2.merge([l, a, b])
        return cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)
    else:
        clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=tile_grid_size)
        return clahe.apply(image)


def denoise_image(image: np.ndarray, strength: int = 10) -> np.ndarray:
    """
    图像降噪
    
    Args:
        image: 输入图像
        strength: 降噪强度
        
    Returns:
        降噪后的图像
    """
    if len(image.shape) == 3:
        return cv2.fastNlMeansDenoisingColored(image, None, strength, strength, 7, 21)
    else:
        return cv2.fastNlMeansDenoising(image, None, strength, 7, 21)


def detect_edges(image: np.ndarray, low_threshold: int = 50, 
                 high_threshold: int = 150) -> np.ndarray:
    """
    边缘检测
    
    Args:
        image: 输入图像
        low_threshold: 低阈值
        high_threshold: 高阈值
        
    Returns:
        边缘图像
    """
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image
    
    return cv2.Canny(gray, low_threshold, high_threshold)


def find_contours(edge_image: np.ndarray) -> list:
    """
    查找轮廓
    
    Args:
        edge_image: 边缘图像
        
    Returns:
        轮廓列表
    """
    contours, _ = cv2.findContours(edge_image, cv2.RETR_EXTERNAL, 
                                    cv2.CHAIN_APPROX_SIMPLE)
    return contours


def draw_line(image: np.ndarray, pt1: Tuple[int, int], pt2: Tuple[int, int],
              color: Tuple[int, int, int] = (0, 255, 0), thickness: int = 2) -> np.ndarray:
    """
    在图像上绘制直线
    
    Args:
        image: 输入图像
        pt1: 起点坐标
        pt2: 终点坐标
        color: 颜色 (BGR)
        thickness: 线条粗细
        
    Returns:
        绘制后的图像
    """
    result = image.copy()
    cv2.line(result, pt1, pt2, color, thickness)
    return result


def draw_rectangle(image: np.ndarray, pt1: Tuple[int, int], pt2: Tuple[int, int],
                   color: Tuple[int, int, int] = (0, 255, 0), thickness: int = 2) -> np.ndarray:
    """
    在图像上绘制矩形
    
    Args:
        image: 输入图像
        pt1: 左上角坐标
        pt2: 右下角坐标
        color: 颜色 (BGR)
        thickness: 线条粗细
        
    Returns:
        绘制后的图像
    """
    result = image.copy()
    cv2.rectangle(result, pt1, pt2, color, thickness)
    return result


def add_text(image: np.ndarray, text: str, position: Tuple[int, int],
             font_scale: float = 1.0, color: Tuple[int, int, int] = (0, 255, 0),
             thickness: int = 2) -> np.ndarray:
    """
    在图像上添加文本
    
    Args:
        image: 输入图像
        text: 文本内容
        position: 文本位置
        font_scale: 字体大小
        color: 颜色 (BGR)
        thickness: 线条粗细
        
    Returns:
        添加文本后的图像
    """
    result = image.copy()
    cv2.putText(result, text, position, cv2.FONT_HERSHEY_SIMPLEX,
                font_scale, color, thickness, cv2.LINE_AA)
    return result


def save_image(image: np.ndarray, output_path: str) -> None:
    """
    保存图像
    
    Args:
        image: 图像数组
        output_path: 输出路径
    """
    cv2.imwrite(output_path, image)
