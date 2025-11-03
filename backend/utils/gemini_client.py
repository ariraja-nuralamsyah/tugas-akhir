import google.generativeai as genai
from config import Config

# Configure Gemini API
genai.configure(api_key=Config.GEMINI_API_KEY)

# Global model instance
_model = None

def get_model():
    """Get Gemini model instance (singleton)"""
    global _model
    
    if _model is None:
        try:
            _model = genai.GenerativeModel('gemini-pro')
            print("✓ Gemini model initialized")
        except Exception as e:
            print(f"✗ Failed to initialize Gemini model: {e}")
            raise
    
    return _model

def test_gemini_connection():
    """Test Gemini API connection"""
    try:
        model = get_model()
        response = model.generate_content("Halo, apa kabar?")
        return response.text
    except Exception as e:
        raise Exception(f"Gemini connection test failed: {e}")

def generate_response(prompt, context=None):
    """
    Generate response using Gemini
    
    Args:
        prompt (str): User prompt
        context (str): Additional context
        
    Returns:
        str: Generated response
    """
    try:
        model = get_model()
        
        # Combine context and prompt if context provided
        full_prompt = prompt
        if context:
            full_prompt = f"{context}\n\n{prompt}"
        
        response = model.generate_content(full_prompt)
        return response.text
    except Exception as e:
        print(f"✗ Gemini generation error: {e}")
        return None

def analyze_intent(user_message):
    """
    Analyze user intent from message
    
    Args:
        user_message (str): User's message
        
    Returns:
        dict: Intent analysis result
    """
    try:
        model = get_model()
        
        prompt = f"""
Analisis pesan pengguna berikut dan tentukan intent-nya.
Klasifikasikan ke dalam salah satu kategori:
- "summary": Pengguna ingin melihat ringkasan keuangan
- "advice": Pengguna meminta saran keuangan
- "query": Pengguna bertanya tentang data keuangan spesifik
- "out_of_scope": Pertanyaan di luar domain keuangan

Pesan pengguna: "{user_message}"

Berikan respons dalam format JSON:
{{
    "intent": "kategori_intent",
    "confidence": 0.0-1.0,
    "keywords": ["kata", "kunci"],
    "requires_data": true/false
}}
"""
        
        response = model.generate_content(prompt)
        # Parse response (simplified - in production, use proper JSON parsing)
        return {
            'intent': 'query',  # Default
            'confidence': 0.8,
            'requires_data': True,
            'raw_response': response.text
        }
    except Exception as e:
        print(f"✗ Intent analysis error: {e}")
        return {
            'intent': 'unknown',
            'confidence': 0.0,
            'requires_data': False
        }

def generate_financial_advice(user_data, user_query):
    """
    Generate financial advice based on user data
    
    Args:
        user_data (dict): User's financial data
        user_query (str): User's question
        
    Returns:
        str: Financial advice
    """
    try:
        model = get_model()
        
        system_prompt = """
Anda adalah asisten keuangan cerdas untuk UMKM di Indonesia.
Tugas Anda:
1. Membantu pengguna memahami kondisi keuangan mereka
2. Memberikan saran finansial berdasarkan data transaksi mereka
3. Menjawab pertanyaan terkait keuangan dengan jelas dan akurat

Aturan:
- Gunakan bahasa Indonesia yang sopan dan mudah dipahami
- Hanya jawab pertanyaan terkait keuangan pengguna
- Berikan jawaban berdasarkan data aktual pengguna
- Sertakan angka dan contoh konkret dalam jawaban Anda
"""
        
        user_context = f"""
Data Keuangan Pengguna:
- Total Pemasukan: Rp {user_data.get('total_income', 0):,.0f}
- Total Pengeluaran: Rp {user_data.get('total_expense', 0):,.0f}
- Saldo: Rp {user_data.get('balance', 0):,.0f}
- Kategori Pengeluaran Terbesar: {user_data.get('top_category', 'N/A')}

Pertanyaan Pengguna: {user_query}
"""
        
        full_prompt = f"{system_prompt}\n\n{user_context}"
        
        response = model.generate_content(full_prompt)
        return response.text
    except Exception as e:
        print(f"✗ Advice generation error: {e}")
        return "Maaf, saya mengalami kesulitan dalam memberikan saran. Silakan coba lagi."

def generate_summary_response(summary_data):
    """
    Generate natural language summary from data
    
    Args:
        summary_data (dict): Financial summary data
        
    Returns:
        str: Natural language summary
    """
    try:
        model = get_model()
        
        prompt = f"""
Buatkan ringkasan keuangan yang mudah dipahami berdasarkan data berikut:

Total Pemasukan: Rp {summary_data.get('total_income', 0):,.0f}
Total Pengeluaran: Rp {summary_data.get('total_expense', 0):,.0f}
Saldo: Rp {summary_data.get('balance', 0):,.0f}
Jumlah Transaksi: {summary_data.get('transaction_count', 0)}

Buatkan ringkasan dalam 2-3 kalimat yang informatif dan mudah dipahami.
"""
        
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"✗ Summary generation error: {e}")
        return "Ringkasan tidak dapat dibuat saat ini."
