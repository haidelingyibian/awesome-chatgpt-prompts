"""配置管理模块"""

from typing import Dict, Any
import os
import yaml


class Config:
    """配置管理类"""
    
    DEFAULT_CONFIG = {
        'detection': {
            'c_line_position': 0.3,
            't_line_position': 0.7,
            'line_width': 0.1,
            'line_height': 0.8,
            'min_line_length': 20,
        },
        'thresholds': {
            'c_line_valid': 50,
            't_line_positive': 40,
            't_line_weak': 20,
            'quality_min': 0.3,
        },
        'preprocessing': {
            'denoise': True,
            'contrast_enhance': True,
            'rotation_correction': True,
            'resize_width': 800,
        },
        'colors': {
            'target_color': 'red',
            'color_tolerance': 30,
        }
    }
    
    def __init__(self, config_path: str = None):
        """
        初始化配置
        
        Args:
            config_path: 配置文件路径
        """
        self.config = self.DEFAULT_CONFIG.copy()
        
        if config_path and os.path.exists(config_path):
            self.load_from_file(config_path)
    
    def load_from_file(self, config_path: str) -> None:
        """
        从YAML文件加载配置
        
        Args:
            config_path: 配置文件路径
        """
        with open(config_path, 'r', encoding='utf-8') as f:
            user_config = yaml.safe_load(f)
            self._merge_config(self.config, user_config)
    
    def _merge_config(self, base: Dict, update: Dict) -> None:
        """
        递归合并配置
        
        Args:
            base: 基础配置
            update: 更新配置
        """
        for key, value in update.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                self._merge_config(base[key], value)
            else:
                base[key] = value
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置项
        
        Args:
            key: 配置键（支持点号分隔，如 'detection.c_line_position'）
            default: 默认值
            
        Returns:
            配置值
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any) -> None:
        """
        设置配置项
        
        Args:
            key: 配置键
            value: 配置值
        """
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value


def get_default_config() -> Config:
    """获取默认配置"""
    return Config()
