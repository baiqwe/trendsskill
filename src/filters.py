"""
过滤模块
用于过滤通用词、低质量关键词等
"""
from typing import List, Tuple, Set
from loguru import logger
from .config import Config


class KeywordFilter:
    """关键词过滤器"""
    
    def __init__(self, config: Config):
        self.config = config
        self.filter_config = config.get('filters', {})
        self.blacklist = set(
            word.lower() 
            for word in self.filter_config.get('blacklist', [])
        )
        self.min_word_length = self.filter_config.get('min_word_length', 3)
        self.min_occurrence = self.filter_config.get('min_occurrence', 2)
        self.min_score = self.config.get('nlp.min_score', 0.3)
    
    def filter_keywords(
        self, 
        keywords: List[Tuple[str, float]], 
        texts: List[str] = None
    ) -> List[Tuple[str, float]]:
        """
        过滤关键词
        
        Args:
            keywords: (关键词, 分数) 列表
            texts: 原始文本列表（用于计算出现频率）
            
        Returns:
            过滤后的关键词列表
        """
        filtered = []
        
        # 统计关键词在文本中的出现频率
        keyword_occurrence = {}
        if texts:
            combined_text_lower = ' '.join(texts).lower()
            for keyword, score in keywords:
                keyword_lower = keyword.lower()
                count = combined_text_lower.count(keyword_lower)
                keyword_occurrence[keyword] = count
        
        for keyword, score in keywords:
            # 1. 分数过滤
            if score < self.min_score:
                continue
            
            # 2. 长度过滤
            if len(keyword) < self.min_word_length:
                continue
            
            # 3. 黑名单过滤
            keyword_lower = keyword.lower()
            if keyword_lower in self.blacklist:
                continue
            
            # 4. 检查是否包含黑名单中的词
            words = keyword_lower.split()
            if any(word in self.blacklist for word in words):
                continue
            
            # 5. 出现频率过滤（如果设置了min_occurrence）
            if texts and keyword in keyword_occurrence:
                if keyword_occurrence[keyword] < self.min_occurrence:
                    continue
            
            # 6. 过滤纯数字
            if keyword.replace(' ', '').replace('#', '').isdigit():
                continue
            
            # 7. 过滤只包含特殊字符的
            if not any(c.isalnum() for c in keyword):
                continue
            
            filtered.append((keyword, score))
        
        # 按分数降序排序
        filtered.sort(key=lambda x: x[1], reverse=True)
        
        logger.info(f"过滤后剩余 {len(filtered)} 个关键词（原始: {len(keywords)}）")
        return filtered
    
    def deduplicate_keywords(
        self, 
        keywords: List[Tuple[str, float]]
    ) -> List[Tuple[str, float]]:
        """
        去重关键词（处理相似的关键词）
        
        Args:
            keywords: (关键词, 分数) 列表
            
        Returns:
            去重后的关键词列表
        """
        seen = set()
        deduplicated = []
        
        for keyword, score in keywords:
            keyword_lower = keyword.lower().strip()
            
            # 简单去重：完全相同的忽略
            if keyword_lower in seen:
                continue
            
            # 检查是否是其他关键词的子串（保留更长的）
            is_substring = False
            for seen_keyword in seen:
                if keyword_lower in seen_keyword or seen_keyword in keyword_lower:
                    # 如果当前关键词更长，替换已存在的
                    if len(keyword_lower) > len(seen_keyword):
                        # 需要从deduplicated中移除旧的
                        deduplicated = [
                            (k, s) for k, s in deduplicated 
                            if k.lower() != seen_keyword
                        ]
                        seen.remove(seen_keyword)
                        break
                    else:
                        is_substring = True
                        break
            
            if not is_substring:
                seen.add(keyword_lower)
                deduplicated.append((keyword, score))
        
        return deduplicated




