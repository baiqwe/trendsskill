"""
梗雷达系统 - Meme 检测和分类模块
"""
import re
from typing import List, Dict, Tuple, Optional
from datetime import datetime, timedelta
from loguru import logger
from collections import Counter


class MemeDetector:
    """Meme 检测器"""
    
    def __init__(self):
        # 新梗特征模式
        self.patterns = {
            'suffixes': [
                r'\w+ify\b',  # kirkify, skibidi-ify
                r'\w+core\b',  # kidcore, weirdcore, normcore
                r'\w+posting\b',  # shitposting, coreposting
                r'\w+pilled\b',  # redpilled, bluepilled
                r'\w+maxxing\b',  # looksmaxxing
                r'\w+cel\b',  # incel, volcel
            ],
            'ai_related': [
                r'deepfake',
                r'face.?swap',
                r'ai.?generated',
                r'midjourney',
                r'stable.?diffusion',
                r'chatgpt',
                r'gpt.?4',
            ],
            'meme_indicators': [
                r'viral',
                r'trending',
                r'meme',
                r'challenge',
                r'dance',
                r'sound',
            ],
        }
        
        # 梗分类关键词
        self.categories = {
            'political': ['redpilled', 'bluepilled', 'woke', 'based', 'cringe'],
            'ai': ['deepfake', 'ai generated', 'chatgpt', 'midjourney'],
            'image': ['meme', 'template', 'format', 'image macro'],
            'video': ['tiktok', 'reels', 'short', 'viral video'],
            'language': ['slang', 'gen z', 'millennial', 'boomer'],
            'culture': ['weirdcore', 'kidcore', 'normcore', 'cottagecore'],
        }
    
    def detect_meme_patterns(self, text: str) -> Dict[str, List[str]]:
        """
        检测文本中的 meme 模式
        
        Returns:
            Dict: 包含检测到的模式
        """
        text_lower = text.lower()
        detected = {
            'suffixes': [],
            'ai_related': [],
            'meme_indicators': [],
            'potential_memes': [],
        }
        
        # 检测后缀模式
        for pattern in self.patterns['suffixes']:
            matches = re.findall(pattern, text_lower, re.IGNORECASE)
            detected['suffixes'].extend(matches)
        
        # 检测 AI 相关词
        for pattern in self.patterns['ai_related']:
            if re.search(pattern, text_lower, re.IGNORECASE):
                detected['ai_related'].append(pattern)
        
        # 检测 meme 指标
        for pattern in self.patterns['meme_indicators']:
            if re.search(pattern, text_lower, re.IGNORECASE):
                detected['meme_indicators'].append(pattern)
        
        # 提取潜在的新词（2-3个词的短语，包含特殊字符或模式）
        words = text.split()
        for i in range(len(words) - 1):
            phrase = f"{words[i]} {words[i+1]}".lower()
            # 检查是否包含 meme 特征
            if any(pattern in phrase for pattern in self.patterns['suffixes']):
                detected['potential_memes'].append(phrase)
        
        return detected
    
    def calculate_virality_score(self, 
                                occurrences: int,
                                time_span_hours: int,
                                platforms: List[str],
                                growth_rate: float = 0.0) -> float:
        """
        计算病毒传播分数
        
        Args:
            occurrences: 出现次数
            time_span_hours: 时间跨度（小时）
            platforms: 出现的平台列表
            growth_rate: 增长率
        
        Returns:
            float: 病毒传播分数 (0-1)
        """
        if time_span_hours == 0:
            return 0.0
        
        # 频率分数（每小时出现次数）
        frequency_score = min(occurrences / max(time_span_hours, 1), 1.0)
        
        # 平台多样性分数
        platform_score = min(len(platforms) / 5.0, 1.0)  # 5个平台满分
        
        # 增长率分数
        growth_score = min(growth_rate / 10.0, 1.0)  # 10倍增长满分
        
        # 综合分数
        virality_score = (
            frequency_score * 0.4 +
            platform_score * 0.3 +
            growth_score * 0.3
        )
        
        return min(virality_score, 1.0)
    
    def classify_meme(self, text: str, context: Dict = None) -> Dict[str, any]:
        """
        分类 meme（基于规则，后续可集成 LLM）
        
        Returns:
            Dict: 分类结果
        """
        text_lower = text.lower()
        
        # 基于关键词分类
        category_scores = {}
        for category, keywords in self.categories.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            if score > 0:
                category_scores[category] = score / len(keywords)
        
        # 确定主要分类
        primary_category = max(category_scores.items(), key=lambda x: x[1])[0] if category_scores else 'unknown'
        
        # 检测语言爆发点
        is_language_breakout = any(
            pattern in text_lower 
            for pattern in self.patterns['suffixes']
        )
        
        return {
            'primary_category': primary_category,
            'category_scores': category_scores,
            'is_language_breakout': is_language_breakout,
            'confidence': max(category_scores.values()) if category_scores else 0.0,
        }
    
    def extract_new_terms(self, texts: List[str], min_occurrences: int = 2) -> List[Dict]:
        """
        从文本流中提取新词
        
        Args:
            texts: 文本列表
            min_occurrences: 最小出现次数
        
        Returns:
            List[Dict]: 新词列表
        """
        # 统计词频
        word_counter = Counter()
        phrase_counter = Counter()
        
        for text in texts:
            words = text.lower().split()
            
            # 单个词
            for word in words:
                # 过滤掉常见词
                if len(word) > 3 and word.isalnum():
                    word_counter[word] += 1
            
            # 2-3 词短语
            for i in range(len(words) - 1):
                phrase = f"{words[i]} {words[i+1]}"
                if len(phrase) > 5:
                    phrase_counter[phrase] += 1
        
        # 提取新词
        new_terms = []
        
        # 检查单个词（降低过滤条件）
        for word, count in word_counter.items():
            if count >= min_occurrences:
                # 检查是否包含 meme 模式
                patterns = self.detect_meme_patterns(word)
                has_patterns = any(patterns.values())
                
                # 即使没有 meme 模式，如果出现次数足够多也显示（降低阈值）
                # 这样可以显示更多潜在的新词
                if has_patterns or count >= 3:  # 出现3次以上就显示
                    new_terms.append({
                        'term': word,
                        'type': 'word',
                        'occurrences': count,
                        'patterns': patterns,
                    })
        
        # 检查短语（降低过滤条件）
        for phrase, count in phrase_counter.items():
            if count >= min_occurrences:
                patterns = self.detect_meme_patterns(phrase)
                has_patterns = any(patterns.values())
                
                # 即使没有 meme 模式，如果出现次数足够多也显示
                if has_patterns or count >= 2:  # 出现2次以上就显示
                    new_terms.append({
                        'term': phrase,
                        'type': 'phrase',
                        'occurrences': count,
                        'patterns': patterns,
                    })
        
        # 按出现次数排序
        new_terms.sort(key=lambda x: x['occurrences'], reverse=True)
        
        return new_terms


