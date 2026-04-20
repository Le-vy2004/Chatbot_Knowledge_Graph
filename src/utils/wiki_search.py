"""
Dynamic Wikipedia Search for Vietnamese History
Search and fetch data on-the-fly when needed, with caching
"""

import wikipedia
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

class WikipediaHistorySearch:
    """Dynamic Wikipedia search for Vietnamese history topics"""
    
    def __init__(self, cache_file: Optional[Path] = None, timeout: int = 5):
        """
        Initialize Wikipedia searcher with caching
        
        Args:
            cache_file: Path to cache file (default: data/wiki_cache.json)
            timeout: Timeout for each Wikipedia request (seconds)
        """
        self.cache_file = cache_file or Path(__file__).parent.parent.parent / "data" / "wiki_cache.json"
        self.timeout = timeout
        self.cache = self._load_cache()
        
        # Set Vietnamese Wikipedia
        wikipedia.set_lang("vi")
    
    def _load_cache(self) -> Dict:
        """Load cache from file if exists"""
        if self.cache_file.exists():
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Could not load cache: {e}")
        return {}
    
    def _save_cache(self):
        """Save cache to file"""
        try:
            self.cache_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(self.cache, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.warning(f"Could not save cache: {e}")
    
    def search_topic(self, query: str, max_results: int = 3) -> List[str]:
        """
        Search Wikipedia for a topic
        
        Args:
            query: Search query
            max_results: Max results to return
            
        Returns:
            List of page titles
        """
        try:
            results = wikipedia.search(query, results=max_results)
            return results if results else []
        except Exception as e:
            logger.warning(f"Search failed for '{query}': {e}")
            return []
    
    def get_page_info(self, page_title: str) -> Optional[Dict]:
        """
        Get page information from Wikipedia with caching
        
        Args:
            page_title: Title of Wikipedia page
            
        Returns:
            Dict with title, url, summary, content
        """
        # Check cache first
        if page_title in self.cache:
            return self.cache[page_title]
        
        try:
            page = wikipedia.page(page_title, auto_suggest=True)
            
            info = {
                "title": page.title,
                "url": page.url,
                "summary": page.summary[:500],  # First 500 chars
                "content": page.content[:2000],  # First 2000 chars for full content
                "cached_at": datetime.now().isoformat()
            }
            
            # Cache it
            self.cache[page_title] = info
            self._save_cache()
            
            return info
        except wikipedia.exceptions.DisambiguationError as e:
            logger.warning(f"Disambiguation for '{page_title}': {len(e.options)} options")
            return None
        except wikipedia.exceptions.PageError:
            logger.warning(f"Page not found: '{page_title}'")
            return None
        except Exception as e:
            logger.warning(f"Error fetching '{page_title}': {e}")
            return None
    
    def search_and_fetch(self, query: str) -> Optional[Dict]:
        """
        Search for a topic and fetch the best result
        
        Args:
            query: Search query (entity name, battle name, etc)
            
        Returns:
            Page info dict or None
        """
        # First try exact cache
        if query in self.cache:
            return self.cache[query]
        
        # Search Wikipedia
        results = self.search_topic(query, max_results=1)
        
        if results:
            page_title = results[0]
            return self.get_page_info(page_title)
        
        return None
    
    def extract_relationships(self, content: str) -> Dict[str, List[str]]:
        """
        Extract potential relationships from content
        
        Args:
            content: Wikipedia page content
            
        Returns:
            Dict with relationship types and entities
        """
        relationships = {
            "battles": [],
            "people": [],
            "events": []
        }
        
        # Simple heuristic: look for specific patterns
        lines = content.split('\n')
        for line in lines[:20]:  # Check first 20 lines
            if 'trận' in line or 'chiến' in line or 'chiến đấu' in line:
                relationships["battles"].append(line[:100])
            if 'năm' in line and any(str(y) in line for y in range(900, 2030)):
                relationships["events"].append(line[:100])
        
        return relationships
    
    def get_entity_facts(self, entity_name: str) -> Dict:
        """
        Get facts about an entity from Wikipedia
        
        Args:
            entity_name: Name of entity (person, battle, dynasty, etc)
            
        Returns:
            Dict with facts like birth, achievements, battles participated, etc
        """
        page_info = self.search_and_fetch(entity_name)
        
        if not page_info:
            return {"found": False, "query": entity_name}
        
        facts = {
            "found": True,
            "name": page_info["title"],
            "summary": page_info["summary"],
            "url": page_info["url"],
            "source": "Wikipedia (Vi)"
        }
        
        # Extract potential relationships
        relationships = self.extract_relationships(page_info["content"])
        if relationships["battles"]:
            facts["battles_mentioned"] = relationships["battles"][:2]
        if relationships["events"]:
            facts["events"] = relationships["events"][:2]
        
        return facts


# Global instance for convenience
_searcher = None

def get_searcher() -> WikipediaHistorySearch:
    """Get global Wikipedia searcher instance"""
    global _searcher
    if _searcher is None:
        _searcher = WikipediaHistorySearch()
    return _searcher


def search_wikipedia(query: str) -> Optional[Dict]:
    """Quick function to search Wikipedia"""
    return get_searcher().search_and_fetch(query)


def get_entity_facts(entity_name: str) -> Dict:
    """Quick function to get entity facts from Wikipedia"""
    return get_searcher().get_entity_facts(entity_name)
