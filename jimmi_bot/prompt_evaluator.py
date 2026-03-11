"""Prompt-Evaluierung und Task-Dekomposition.

Analysiert Benutzer-Prompts um:
1. Intent zu erkennen (Was will der User?)
2. Komplexität einzuschätzen (Einfach / Mittel / Komplex)
3. Entitäten zu extrahieren (Dateinamen, Spalten, Begriffe)
4. Komplexe Aufgaben in Subtasks zu zerlegen

Der User wird NICHT mit JSON oder technischen Details konfrontiert.
"""

import json
import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional

from loguru import logger


class PromptIntent(Enum):
    """Klassifizierung der Benutzerabsicht."""
    FILE_READ = "datei_lesen"
    FILE_WRITE = "datei_erstellen"
    FILE_SEARCH = "datei_suchen"
    FILE_LIST = "dateien_auflisten"
    EXCEL_OPERATION = "excel_operation"
    WEB_SEARCH = "websuche"
    SYSTEM_COMMAND = "system_befehl"
    SYSTEM_INFO = "system_info"
    CLIPBOARD = "zwischenablage"
    CALENDAR = "kalender"
    CHART = "diagramm"
    SPEECH = "sprachausgabe"
    CHAT = "chat"
    MULTI_STEP = "multi_step"
    UNKNOWN = "unbekannt"


class PromptComplexity(Enum):
    """Komplexitätsstufe der Anfrage."""
    SIMPLE = "einfach"       # 1 Tool-Call
    MEDIUM = "mittel"        # 2-3 Tool-Calls
    COMPLEX = "komplex"      # 4+ Tool-Calls, erfordert Planung


@dataclass
class PromptAnalysis:
    """Ergebnis der Prompt-Analyse.
    
    Wird intern verwendet, NICHT dem User als JSON angezeigt.
    """
    original_prompt: str
    intent: PromptIntent
    complexity: PromptComplexity
    entities: dict = field(default_factory=dict)
    subtasks: list = field(default_factory=list)
    confidence: float = 0.0
    summary: str = ""  # Menschenlesbare Zusammenfassung
    
    def to_user_friendly(self) -> str:
        """Erstellt eine benutzerfreundliche Beschreibung (kein JSON!)."""
        intent_labels = {
            PromptIntent.FILE_READ: "📄 Datei lesen",
            PromptIntent.FILE_WRITE: "📝 Datei erstellen",
            PromptIntent.FILE_SEARCH: "🔍 In Datei suchen",
            PromptIntent.FILE_LIST: "📂 Dateien auflisten",
            PromptIntent.EXCEL_OPERATION: "📊 Excel-Operation",
            PromptIntent.WEB_SEARCH: "🌐 Websuche",
            PromptIntent.SYSTEM_COMMAND: "💻 Systembefehl",
            PromptIntent.SYSTEM_INFO: "💻 Systeminformation",
            PromptIntent.CLIPBOARD: "📋 Zwischenablage",
            PromptIntent.CALENDAR: "🗓️ Kalender",
            PromptIntent.CHART: "📈 Diagramm",
            PromptIntent.SPEECH: "🔊 Sprachausgabe",
            PromptIntent.CHAT: "💬 Chat",
            PromptIntent.MULTI_STEP: "🔄 Mehrstufige Aufgabe",
            PromptIntent.UNKNOWN: "❓ Allgemeine Anfrage",
        }
        
        complexity_labels = {
            PromptComplexity.SIMPLE: "Einfach",
            PromptComplexity.MEDIUM: "Mittel",
            PromptComplexity.COMPLEX: "Komplex",
        }
        
        label = intent_labels.get(self.intent, "❓ Unbekannt")
        comp = complexity_labels.get(self.complexity, "?")
        
        result = f"{label} ({comp})"
        if self.subtasks:
            result += f" – {len(self.subtasks)} Schritte"
        
        return result


class PromptEvaluator:
    """Evaluiert und klassifiziert Benutzer-Prompts.
    
    Nutzt regelbasierte Analyse für schnelle lokale Klassifizierung.
    Bei komplexen Prompts wird optional ein LLM-Call für die Dekomposition genutzt.
    """
    
    # Keyword patterns for intent detection
    INTENT_PATTERNS = {
        PromptIntent.FILE_READ: [
            r"\b(lies|lese|lesen|öffne|zeig|anzeigen|read|show|open)\b.*\b(datei|file|dokument|text)\b",
            r"\b(datei|file)\b.*\b(lesen|anzeigen|öffnen)\b",
            r"\.(txt|md|log|cfg|ini|conf)\b",
        ],
        PromptIntent.FILE_WRITE: [
            r"\b(erstell|schreib|erzeug|create|write|make)\b.*\b(datei|file|dokument|word|docx)\b",
            r"\b(word|docx)\b.*\b(erstell|schreib)\b",
        ],
        PromptIntent.FILE_SEARCH: [
            r"\b(such|find|suche|durchsuch|search|grep)\b.*\b(datei|file|in)\b",
        ],
        PromptIntent.FILE_LIST: [
            r"\b(zeig|list|zeige|auflisten|welche)\b.*\b(dateien|files|ordner|verzeichnis|workspace)\b",
            r"\b(dateien|files)\b.*\b(zeig|list|auflisten)\b",
        ],
        PromptIntent.EXCEL_OPERATION: [
            r"\b(excel|xlsx|csv|tabelle|spalte|column|summ|sortier|filter)\b",
        ],
        PromptIntent.WEB_SEARCH: [
            r"\b(such|google|web|internet|online|recherch|search)\b",
            r"\b(was ist|wer ist|wie funktioniert|erkläre)\b",
        ],
        PromptIntent.SYSTEM_COMMAND: [
            r"\b(führe aus|terminal|cmd|command|befehl|ausführ|execute|run)\b",
            r"\b(pip|npm|python|git|dir|ls)\b",
        ],
        PromptIntent.SYSTEM_INFO: [
            r"\b(system|info|information|cpu|ram|speicher|prozessor)\b",
        ],
        PromptIntent.CLIPBOARD: [
            r"\b(clipboard|zwischenablage|kopier|einfüg|copy|paste)\b",
        ],
        PromptIntent.CALENDAR: [
            r"\b(kalender|calendar|termin|event|ics)\b",
        ],
        PromptIntent.CHART: [
            r"\b(diagramm|chart|grafik|graph|balken|plot)\b",
        ],
        PromptIntent.SPEECH: [
            r"\b(sag|sprich|vorlesen|say|speak)\b",
        ],
    }
    
    # Multi-step keywords (if multiple intents in one prompt)
    MULTI_STEP_KEYWORDS = [
        r"\b(und dann|danach|anschließend|und|dann)\b",
        r"\b(zuerst.*dann|erst.*dann)\b",
        r"\b(zusammenfass.*erstell|such.*schreib|lies.*und)\b",
    ]
    
    # Entity extraction patterns
    ENTITY_PATTERNS = {
        "filename": r"['\"]?(\w[\w.\-_]+\.\w+)['\"]?",
        "column": r"\b(?:spalte|column)\s+['\"]?(\w+)['\"]?",
        "search_term": r"(?:nach|for|suche)\s+['\"]([^'\"]+)['\"]",
        "number": r"\b(\d+)\b",
    }
    
    def __init__(self):
        logger.debug("PromptEvaluator initialisiert")
    
    def evaluate(self, prompt: str) -> PromptAnalysis:
        """Analysiert einen Prompt und gibt eine PromptAnalysis zurück.
        
        Args:
            prompt: Der Benutzer-Prompt als String
            
        Returns:
            PromptAnalysis mit Intent, Komplexität, Entitäten
        """
        logger.info(f"Evaluiere Prompt: '{prompt[:60]}...'")
        
        prompt_lower = prompt.lower()
        
        # Step 1: Detect intent(s)
        detected_intents = self._detect_intents(prompt_lower)
        
        # Step 2: Check for multi-step
        is_multi_step = self._check_multi_step(prompt_lower, detected_intents)
        
        # Step 3: Determine primary intent
        if is_multi_step:
            primary_intent = PromptIntent.MULTI_STEP
        elif detected_intents:
            primary_intent = detected_intents[0]
        else:
            primary_intent = PromptIntent.UNKNOWN
        
        # Step 4: Determine complexity
        complexity = self._assess_complexity(detected_intents, is_multi_step, prompt_lower)
        
        # Step 5: Extract entities
        entities = self._extract_entities(prompt)
        
        # Step 6: Generate subtasks for complex prompts
        subtasks = []
        if complexity == PromptComplexity.COMPLEX or is_multi_step:
            subtasks = self._decompose_tasks(prompt_lower, detected_intents)
        
        # Step 7: Calculate confidence
        confidence = self._calculate_confidence(detected_intents, entities)
        
        # Step 8: Create human-readable summary
        summary = self._create_summary(primary_intent, entities, subtasks)
        
        analysis = PromptAnalysis(
            original_prompt=prompt,
            intent=primary_intent,
            complexity=complexity,
            entities=entities,
            subtasks=subtasks,
            confidence=confidence,
            summary=summary,
        )
        
        logger.debug(f"Analyse: intent={primary_intent.value}, complexity={complexity.value}, confidence={confidence:.2f}")
        return analysis
    
    def _detect_intents(self, prompt_lower: str) -> list:
        """Erkennt alle Intents im Prompt über Regex-Patterns."""
        detected = []
        for intent, patterns in self.INTENT_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, prompt_lower):
                    if intent not in detected:
                        detected.append(intent)
                    break
        return detected
    
    def _check_multi_step(self, prompt_lower: str, intents: list) -> bool:
        """Prüft ob der Prompt mehrere Schritte erfordert."""
        # Multiple intents detected
        if len(intents) >= 2:
            return True
        
        # Multi-step keywords
        for pattern in self.MULTI_STEP_KEYWORDS:
            if re.search(pattern, prompt_lower):
                return True
        
        return False
    
    def _assess_complexity(self, intents: list, is_multi_step: bool, prompt_lower: str) -> PromptComplexity:
        """Schätzt die Komplexität der Anfrage ein."""
        if is_multi_step or len(intents) >= 3:
            return PromptComplexity.COMPLEX
        elif len(intents) == 2:
            return PromptComplexity.MEDIUM
        else:
            # Check prompt length as additional signal
            if len(prompt_lower.split()) > 20:
                return PromptComplexity.MEDIUM
            return PromptComplexity.SIMPLE
    
    def _extract_entities(self, prompt: str) -> dict:
        """Extrahiert relevante Entitäten (Dateinamen, Spalten, etc.)."""
        entities = {}
        
        for entity_type, pattern in self.ENTITY_PATTERNS.items():
            matches = re.findall(pattern, prompt, re.IGNORECASE)
            if matches:
                if entity_type == "filename":
                    # Filter out common false positives
                    matches = [m for m in matches if not m.startswith(('.', '_')) and '.' in m]
                entities[entity_type] = matches if len(matches) > 1 else matches[0]
        
        return entities
    
    def _decompose_tasks(self, prompt_lower: str, intents: list) -> list:
        """Zerlegt komplexe Prompts in Subtasks."""
        subtasks = []
        
        # Simple rule-based decomposition
        # Split on connecting keywords
        parts = re.split(r'\b(?:und dann|danach|anschließend)\b', prompt_lower)
        
        if len(parts) > 1:
            for i, part in enumerate(parts):
                part = part.strip()
                if part:
                    subtasks.append({
                        "step": i + 1,
                        "description": part.capitalize(),
                        "status": "ausstehend",
                    })
        elif intents:
            # If we have multiple intents but no explicit splitting keywords
            for i, intent in enumerate(intents):
                intent_label = intent.value.replace("_", " ").capitalize()
                subtasks.append({
                    "step": i + 1,
                    "description": intent_label,
                    "status": "ausstehend",
                })
        
        return subtasks
    
    def _calculate_confidence(self, intents: list, entities: dict) -> float:
        """Berechnet einen Konfidenz-Score für die Analyse."""
        score = 0.3  # Base score
        
        if intents:
            score += 0.3  # Intent detected
        if entities:
            score += 0.2  # Entities found
        if len(intents) == 1:
            score += 0.1  # Clear single intent
        if entities.get("filename"):
            score += 0.1  # File reference found
        
        return min(score, 1.0)
    
    def _create_summary(self, intent: PromptIntent, entities: dict, subtasks: list) -> str:
        """Erstellt eine menschenlesbare Zusammenfassung der Analyse."""
        intent_summaries = {
            PromptIntent.FILE_READ: "Datei wird gelesen",
            PromptIntent.FILE_WRITE: "Datei wird erstellt",
            PromptIntent.FILE_SEARCH: "Datei wird durchsucht",
            PromptIntent.FILE_LIST: "Dateien werden aufgelistet",
            PromptIntent.EXCEL_OPERATION: "Excel-Operation wird ausgeführt",
            PromptIntent.WEB_SEARCH: "Websuche wird durchgeführt",
            PromptIntent.SYSTEM_COMMAND: "Systembefehl wird ausgeführt",
            PromptIntent.SYSTEM_INFO: "Systeminformationen werden abgerufen",
            PromptIntent.CLIPBOARD: "Zwischenablage wird verwaltet",
            PromptIntent.CALENDAR: "Kalender wird abgefragt",
            PromptIntent.CHART: "Diagramm wird erstellt",
            PromptIntent.SPEECH: "Text wird vorgelesen",
            PromptIntent.CHAT: "Chat-Antwort wird generiert",
            PromptIntent.MULTI_STEP: f"Mehrstufige Aufgabe mit {len(subtasks)} Schritten",
            PromptIntent.UNKNOWN: "Anfrage wird analysiert",
        }
        
        summary = intent_summaries.get(intent, "Anfrage wird verarbeitet")
        
        if entities.get("filename"):
            filename = entities["filename"]
            if isinstance(filename, list):
                filename = filename[0]
            summary += f" ({filename})"
        
        return summary
