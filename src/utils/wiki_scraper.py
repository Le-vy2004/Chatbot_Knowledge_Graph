"""
Wikipedia Scraper for Vietnamese History
Tự động fetch dữ liệu từ Wikipedia về lịch sử Việt Nam
"""

import wikipedia
import json
from pathlib import Path
from typing import Dict, List, Any
import logging

# Configure Wikipedia language
wikipedia.set_lang("vi")

logger = logging.getLogger(__name__)

class VietnameseHistoryScraper:
    """Scrape Vietnamese history data from Wikipedia"""
    
    def __init__(self):
        self.data = {
            "dynasties": [],
            "heroes": [],
            "battles": [],
            "generals": [],
            "relationships": []
        }
    
    def scrape_dynasty(self, dynasty_name: str) -> Dict[str, Any]:
        """Scrape information about a dynasty"""
        try:
            page = wikipedia.page(dynasty_name)
            return {
                "name": dynasty_name,
                "summary": page.summary[:500],
                "url": page.url,
                "content": page.content[:1000]
            }
        except Exception as e:
            logger.warning(f"Could not fetch {dynasty_name}: {e}")
            return None
    
    def scrape_historical_figure(self, name: str) -> Dict[str, Any]:
        """Scrape information about a historical figure"""
        try:
            page = wikipedia.page(name)
            return {
                "name": name,
                "summary": page.summary[:500],
                "url": page.url,
                "content": page.content[:1000]
            }
        except Exception as e:
            logger.warning(f"Could not fetch {name}: {e}")
            return None
    
    def scrape_battle(self, battle_name: str) -> Dict[str, Any]:
        """Scrape information about a battle"""
        try:
            page = wikipedia.page(battle_name)
            return {
                "name": battle_name,
                "summary": page.summary[:500],
                "url": page.url,
                "content": page.content[:1000]
            }
        except Exception as e:
            logger.warning(f"Could not fetch {battle_name}: {e}")
            return None
    
    def scrape_all(self) -> Dict[str, List]:
        """Scrape all major Vietnamese history topics"""
        
        print("🔄 Scraping Vietnamese History from Wikipedia...")
        
        # Dynasties to scrape
        dynasties = [
            "Nhà Ngô", "Nhà Đinh", "Nhà Tiền Lê", "Nhà Lý",
            "Nhà Trần", "Nhà Hồ", "Nhà Hậu Lê", "Nhà Tây Sơn", "Nhà Nguyễn"
        ]
        
        # Historical figures
        figures = [
            "Ngô Quyền", "Trần Hưng Đạo", "Lý Thái Tổ", "Lê Lợi",
            "Nguyễn Huệ", "Hồ Chí Minh", "Võ Nguyên Giáp",
            "Trần Quốc Tuấn", "Lê Thanh Tông", "Quang Trung",
            "Hai Bà Trưng", "Triệu Vũ", "Tây Sơn"
        ]
        
        # Battles
        battles = [
            "Trận Bạch Đằng 938", "Trận Bạch Đằng 1288",
            "Trận Ngọc Hồi - Đống Đa", "Trận Điện Biên Phủ",
            "Khởi nghĩa Hai Bà Trưng", "Chiến dịch Hà Nội - Hải Phòng"
        ]
        
        # Scrape dynasties
        print("📖 Scraping dynasties...")
        for dynasty in dynasties:
            info = self.scrape_dynasty(dynasty)
            if info:
                self.data["dynasties"].append(info)
                print(f"  ✓ {dynasty}")
        
        # Scrape figures
        print("👑 Scraping historical figures...")
        for figure in figures:
            info = self.scrape_historical_figure(figure)
            if info:
                self.data["heroes"].append(info)
                print(f"  ✓ {figure}")
        
        # Scrape battles
        print("⚔️ Scraping battles...")
        for battle in battles:
            info = self.scrape_battle(battle)
            if info:
                self.data["battles"].append(info)
                print(f"  ✓ {battle}")
        
        return self.data
    
    def save_to_file(self, filepath: str = "data/vn_history_wiki.json"):
        """Save scraped data to JSON file"""
        Path(filepath).parent.mkdir(exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
        print(f"✅ Saved to {filepath}")
    
    def display_summary(self):
        """Display summary of scraped data"""
        print("\n" + "="*60)
        print("📊 SCRAPED DATA SUMMARY")
        print("="*60)
        print(f"Dynasties: {len(self.data['dynasties'])}")
        print(f"Historical Figures: {len(self.data['heroes'])}")
        print(f"Battles: {len(self.data['battles'])}")
        print(f"Generals: {len(self.data['generals'])}")
        print("="*60)


if __name__ == "__main__":
    scraper = VietnameseHistoryScraper()
    scraper.scrape_all()
    scraper.save_to_file()
    scraper.display_summary()
