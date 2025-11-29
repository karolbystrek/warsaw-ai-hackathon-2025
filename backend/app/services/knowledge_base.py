"""
Knowledge Base - tracks known projects, clients, and categories
"""
import json
import os
from typing import Set
from ..schemas.metadata import ThreadMetadataExtraction


class KnowledgeBase:
    """Manages state of known projects, clients, and categories"""
    
    def __init__(self, filepath: str = "knowledge_base.json"):
        self.filepath = filepath
        self.projects: Set[str] = set()
        self.clients: Set[str] = set()
        self.categories: Set[str] = set()
        self.load()
    
    def load(self):
        """Load existing knowledge base from file"""
        if os.path.exists(self.filepath):
            try:
                with open(self.filepath, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.projects = set(data.get("projects", []))
                    self.clients = set(data.get("clients", []))
                    self.categories = set(data.get("categories", []))
            except Exception as e:
                print(f"Error loading knowledge base: {e}")
    
    def save(self):
        """Save knowledge base to file"""
        try:
            with open(self.filepath, 'w', encoding='utf-8') as f:
                json.dump({
                    "projects": sorted(list(self.projects)),
                    "clients": sorted(list(self.clients)),
                    "categories": sorted(list(self.categories))
                }, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving knowledge base: {e}")
    
    def update(self, result: ThreadMetadataExtraction):
        """Add new entities to knowledge base if LLM detected something new"""
        if result.client_name and result.client_name not in ["Unknown", ""]:
            self.clients.add(result.client_name)
        
        if result.project_name:
            self.projects.add(result.project_name)
        
        if result.category:
            self.categories.add(result.category)
