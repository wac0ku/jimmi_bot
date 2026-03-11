"""
Web search tools for Jimmi Bot.
"""

from loguru import logger
from duckduckgo_search import DDGS
from jimmi_bot.tools.registry import register_tool

@register_tool
def google_search(query: str, num_results: int = 5):
    """
    Führt eine Websuche (via DuckDuckGo) durch und gibt Titel, URL und eine Kurzbeschreibung zurück.
    Hinweis: Der Name 'google_search' wird aus Kompatibilitätsgründen beibehalten, nutzt aber DuckDuckGo.
    """
    logger.info(f"Führe Websuche aus: {query}")
    
    try:
        results = list(DDGS().text(query, max_results=num_results, backend='html'))
        formatted_results = []
        for i, res in enumerate(results, 1):
            title = res.get('title', 'Kein Titel')
            link = res.get('href', 'Kein Link')
            body = res.get('body', 'Keine Beschreibung')
            
            formatted_results.append(
                f"{i}. {title}\n   Link: {link}\n   Info: {body}\n"
            )
        
        if not formatted_results:
            return "Keine Ergebnisse gefunden."
            
        return "\n".join(formatted_results)
    except Exception as e:
        logger.exception(f"Fehler bei der Websuche: {query}")
        return f"Fehler bei der Websuche: {e}"
