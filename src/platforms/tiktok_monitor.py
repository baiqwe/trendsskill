"""
TikTok监控模块
使用Playwright或Selenium抓取TikTok Creative Center的热门Hashtags
"""
import time
from typing import List, Dict
from loguru import logger
from ..config import Config

try:
    from playwright.sync_api import sync_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False
    logger.warning("Playwright未安装，TikTok监控将使用Selenium")

try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.options import Options
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False
    logger.warning("Selenium未安装，TikTok监控将不可用")


class TikTokMonitor:
    """TikTok热词监控"""
    
    def __init__(self, config: Config):
        self.config = config
        self.platform_config = config.get_platform_config('tiktok')
        self.url = self.platform_config.get(
            'creative_center_url',
            'https://ads.tiktok.com/business/creativecenter/inspiration/popular/hashtag/pc/en'
        )
        self.use_playwright = self.platform_config.get('use_playwright', True)
        self.headless = self.platform_config.get('headless', True)
        self.wait_timeout = self.platform_config.get('wait_timeout', 30000)
    
    def fetch_trending_hashtags(self) -> List[Dict]:
        """
        获取热门Hashtags
        
        Returns:
            List[Dict]: 包含hashtag, views, platform等信息的列表
        """
        if self.use_playwright and PLAYWRIGHT_AVAILABLE:
            return self._fetch_via_playwright()
        elif SELENIUM_AVAILABLE:
            return self._fetch_via_selenium()
        else:
            logger.error("Playwright和Selenium都未安装，无法监控TikTok")
            return []
    
    def _fetch_via_playwright(self) -> List[Dict]:
        """使用Playwright抓取（推荐，更快更稳定）"""
        hashtags = []
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=self.headless)
                context = browser.new_context(
                    user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
                )
                page = context.new_page()
                
                logger.info(f"正在访问TikTok Creative Center: {self.url}")
                page.goto(self.url, wait_until='networkidle', timeout=self.wait_timeout)
                
                # 等待页面加载
                time.sleep(3)
                
                # TikTok Creative Center的Hashtag通常在特定的CSS选择器中
                # 注意：实际的选择器可能需要根据页面结构调整
                try:
                    # 尝试多种可能的选择器
                    hashtag_elements = page.query_selector_all(
                        'div[class*="hashtag"], span[class*="hashtag"], a[class*="hashtag"]'
                    )
                    
                    if not hashtag_elements:
                        # 备用选择器
                        hashtag_elements = page.query_selector_all('text=/^#/')
                    
                    logger.info(f"找到 {len(hashtag_elements)} 个Hashtag元素")
                    
                    seen_hashtags = set()
                    for element in hashtag_elements[:50]:  # 限制数量
                        try:
                            text = element.inner_text().strip()
                            if text and text.startswith('#') and text not in seen_hashtags:
                                seen_hashtags.add(text)
                                hashtags.append({
                                    'hashtag': text,
                                    'title': text,  # 用于统一接口
                                    'views': 0,  # TikTok Creative Center可能不显示具体浏览量
                                    'url': f"https://www.tiktok.com/tag/{text.replace('#', '')}",
                                    'platform': 'tiktok'
                                })
                        except Exception as e:
                            logger.debug(f"提取Hashtag失败: {e}")
                            continue
                    
                except Exception as e:
                    logger.error(f"解析TikTok页面失败: {e}")
                    # 尝试保存页面HTML用于调试
                    html = page.content()
                    logger.debug(f"页面HTML长度: {len(html)}")
                
                browser.close()
                
        except Exception as e:
            logger.error(f"Playwright抓取TikTok失败: {e}")
        
        logger.info(f"从TikTok获取了 {len(hashtags)} 个热门Hashtag")
        return hashtags
    
    def _fetch_via_selenium(self) -> List[Dict]:
        """使用Selenium抓取（备用方案）"""
        hashtags = []
        
        try:
            chrome_options = Options()
            if self.headless:
                chrome_options.add_argument('--headless')
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument(
                'user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            )
            
            driver = webdriver.Chrome(options=chrome_options)
            driver.get(self.url)
            
            # 等待页面加载
            wait = WebDriverWait(driver, 30)
            wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
            time.sleep(5)  # 额外等待JavaScript渲染
            
            # 查找Hashtag元素（选择器可能需要调整）
            elements = driver.find_elements(By.CSS_SELECTOR, 'div[class*="hashtag"], span[class*="hashtag"]')
            
            seen_hashtags = set()
            for element in elements[:50]:
                try:
                    text = element.text.strip()
                    if text and text.startswith('#') and text not in seen_hashtags:
                        seen_hashtags.add(text)
                        hashtags.append({
                            'hashtag': text,
                            'title': text,
                            'views': 0,
                            'url': f"https://www.tiktok.com/tag/{text.replace('#', '')}",
                            'platform': 'tiktok'
                        })
                except Exception:
                    continue
            
            driver.quit()
            
        except Exception as e:
            logger.error(f"Selenium抓取TikTok失败: {e}")
        
        logger.info(f"从TikTok获取了 {len(hashtags)} 个热门Hashtag")
        return hashtags
    
    def extract_texts(self, hashtags: List[Dict]) -> List[str]:
        """从Hashtag中提取文本"""
        return [item.get('hashtag', item.get('title', '')) for item in hashtags]




