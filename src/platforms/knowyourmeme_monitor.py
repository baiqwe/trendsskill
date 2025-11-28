"""
KnowYourMeme 监控模块
监控 KnowYourMeme 网站的新条目
"""
import requests
from bs4 import BeautifulSoup
from typing import List, Dict
from loguru import logger
from datetime import datetime
from ..config import Config


class KnowYourMemeMonitor:
    """KnowYourMeme 监控"""
    
    def __init__(self, config: Config):
        self.config = config
        self.platform_config = config.get_platform_config('knowyourmeme')
        self.base_url = "https://knowyourmeme.com"
        self.new_entries_url = f"{self.base_url}/entries/new"
    
    def fetch_new_entries(self) -> List[Dict]:
        """
        获取新条目
        
        Returns:
            List[Dict]: 包含条目信息的列表
        """
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            }
            
            response = requests.get(self.new_entries_url, headers=headers, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            entries = []
            
            # 查找条目列表（需要根据实际页面结构调整）
            entry_elements = soup.find_all(['div', 'article'], class_=lambda x: x and 'entry' in str(x).lower())
            
            for element in entry_elements[:20]:  # 限制前20个
                try:
                    # 提取标题
                    title_elem = element.find(['a', 'h2', 'h3'])
                    if not title_elem:
                        continue
                    
                    title = title_elem.get_text(strip=True)
                    link = title_elem.get('href', '')
                    
                    # 提取描述
                    desc_elem = element.find(['p', 'div'], class_=lambda x: x and 'description' in str(x).lower())
                    description = desc_elem.get_text(strip=True) if desc_elem else ''
                    
                    # 提取日期
                    date_elem = element.find(['time', 'span'], class_=lambda x: x and 'date' in str(x).lower())
                    date_str = date_elem.get_text(strip=True) if date_elem else ''
                    
                    entries.append({
                        'title': title,
                        'description': description,
                        'url': f"{self.base_url}{link}" if link and not link.startswith('http') else link,
                        'date': date_str,
                        'platform': 'knowyourmeme',
                        'detected_at': datetime.now().isoformat(),
                    })
                except Exception as e:
                    logger.debug(f"解析条目失败: {e}")
                    continue
            
            logger.info(f"从 KnowYourMeme 获取了 {len(entries)} 个新条目")
            return entries
            
        except Exception as e:
            logger.error(f"KnowYourMeme 监控失败: {e}")
            return []
    
    def extract_texts(self, entries: List[Dict]) -> List[str]:
        """从条目中提取文本"""
        texts = []
        for entry in entries:
            text = f"{entry.get('title', '')} {entry.get('description', '')}".strip()
            if text:
                texts.append(text)
        return texts



