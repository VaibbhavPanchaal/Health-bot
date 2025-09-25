from typing import Dict, List, Optional
import json
import os
from pathlib import Path

class MedicalKnowledgeGraph:
    def __init__(self, data_dir: str = "kb"):
        self.graph = {}
        self.data_dir = Path(data_dir)
        self._load_knowledge_base()
    
    def _load_knowledge_base(self):
        """Load all markdown files from the knowledge base directory."""
        if not self.data_dir.exists():
            self.data_dir.mkdir(parents=True)
            return
            
        for md_file in self.data_dir.glob("*.md"):
            self._process_knowledge_file(md_file)
    
    def _process_knowledge_file(self, file_path: Path):
        """Process a single markdown file and add its content to the graph."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # Extract title (first line without #)
            title = content.split('\n')[0].lstrip('#').strip()
            
            # Simple content processing - in a real app, you'd want more sophisticated parsing
            self.graph[title.lower()] = {
                'content': content,
                'title': title,
                'topics': self._extract_topics(content),
                'related': []  # Will be populated based on content relationships
            }
            
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
    
    def _extract_topics(self, content: str) -> List[str]:
        """Extract key topics from content (simplified version)."""
        # Look for markdown headers to identify sections
        topics = []
        for line in content.split('\n'):
            if line.startswith('## '):
                topics.append(line.lstrip('#').strip())
        return topics
    
    def search(self, query: str) -> List[Dict]:
        """Search for relevant content based on the query."""
        query = query.lower()
        results = []
        
        for title, data in self.graph.items():
            # Simple keyword matching - replace with better search in production
            if query in title or any(query in topic.lower() for topic in data['topics']):
                results.append({
                    'title': data['title'],
                    'snippet': ' '.join(data['content'].split('\n')[:3]),
                    'relevance': self._calculate_relevance(query, data)
                })
        
        # Sort by relevance
        return sorted(results, key=lambda x: x['relevance'], reverse=True)
    
    def _calculate_relevance(self, query: str, data: Dict) -> float:
        """Calculate relevance score for search results."""
        score = 0.0
        
        # Title match
        if query in data['title'].lower():
            score += 2.0
            
        # Topic matches
        score += 0.5 * sum(1 for topic in data['topics'] if query in topic.lower())
        
        # Content match (simplified)
        score += 0.1 * data['content'].lower().count(query)
        
        return score

# Example usage
if __name__ == "__main__":
    # Initialize with the knowledge base directory
    kg = MedicalKnowledgeGraph("kb")
    
    # Search for relevant information
    results = kg.search("diabetes symptoms")
    print(f"Found {len(results)} results:")
    for i, result in enumerate(results[:3], 1):
        print(f"{i}. {result['title']} (relevance: {result['relevance']:.2f})")
        print(f"   {result['snippet'][:100]}...\n")
