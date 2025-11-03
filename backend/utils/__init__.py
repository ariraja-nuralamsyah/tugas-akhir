# Utils package
from .db import get_db, get_client, get_users_collection, get_transactions_collection, get_knowledge_base_collection
from .solr_client import get_solr_client, search_knowledge
from .gemini_client import get_model, generate_response, analyze_intent, generate_financial_advice

__all__ = [
    'get_db',
    'get_client',
    'get_users_collection',
    'get_transactions_collection',
    'get_knowledge_base_collection',
    'get_solr_client',
    'search_knowledge',
    'get_model',
    'generate_response',
    'analyze_intent',
    'generate_financial_advice'
]
