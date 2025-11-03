import pysolr
from config import Config

# Global Solr client
_solr = None

def get_solr_client():
    """Get Solr client instance (singleton)"""
    global _solr
    
    if _solr is None:
        try:
            solr_url = f"{Config.SOLR_URL}/{Config.SOLR_CORE}"
            _solr = pysolr.Solr(solr_url, always_commit=True, timeout=10)
            # Test connection
            _solr.ping()
            print(f"✓ Connected to Solr at {solr_url}")
        except Exception as e:
            print(f"✗ Failed to connect to Solr: {e}")
            raise
    
    return _solr

def search_knowledge(query, rows=10):
    """
    Search knowledge base using Solr
    
    Args:
        query (str): Search query
        rows (int): Number of results to return
        
    Returns:
        list: Search results
    """
    try:
        solr = get_solr_client()
        results = solr.search(query, rows=rows)
        
        return [{
            'id': doc.get('id'),
            'title': doc.get('title'),
            'content': doc.get('content'),
            'tags': doc.get('tags', []),
            'category': doc.get('category'),
            'score': doc.get('score', 0)
        } for doc in results]
    except Exception as e:
        print(f"✗ Solr search error: {e}")
        return []

def index_document(doc_id, title, content, tags=None, category=None):
    """
    Index a document in Solr
    
    Args:
        doc_id (str): Document ID
        title (str): Document title
        content (str): Document content
        tags (list): Document tags
        category (str): Document category
        
    Returns:
        bool: Success status
    """
    try:
        solr = get_solr_client()
        
        document = {
            'id': doc_id,
            'title': title,
            'content': content,
            'tags': tags or [],
            'category': category or 'general'
        }
        
        solr.add([document])
        print(f"✓ Indexed document: {doc_id}")
        return True
    except Exception as e:
        print(f"✗ Failed to index document: {e}")
        return False

def delete_document(doc_id):
    """
    Delete a document from Solr
    
    Args:
        doc_id (str): Document ID
        
    Returns:
        bool: Success status
    """
    try:
        solr = get_solr_client()
        solr.delete(id=doc_id)
        print(f"✓ Deleted document: {doc_id}")
        return True
    except Exception as e:
        print(f"✗ Failed to delete document: {e}")
        return False

def clear_index():
    """
    Clear all documents from Solr index
    
    Returns:
        bool: Success status
    """
    try:
        solr = get_solr_client()
        solr.delete(q='*:*')
        print("✓ Cleared Solr index")
        return True
    except Exception as e:
        print(f"✗ Failed to clear index: {e}")
        return False

def get_document_count():
    """
    Get total number of documents in Solr
    
    Returns:
        int: Document count
    """
    try:
        solr = get_solr_client()
        results = solr.search('*:*', rows=0)
        return results.hits
    except Exception as e:
        print(f"✗ Failed to get document count: {e}")
        return 0
