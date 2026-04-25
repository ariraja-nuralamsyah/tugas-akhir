import google.generativeai as genai
from google.generativeai.types import content_types
from config import Config
import json

# Configure Gemini API
genai.configure(api_key=Config.GEMINI_API_KEY)

# Global model instance
_model = None
_model_with_tools = None

def get_model():
    """Get Gemini model instance (singleton)"""
    global _model
    
    if _model is None:
        try:
            _model = genai.GenerativeModel('gemini-2.5-flash')
            print("✓ Gemini model initialized")
        except Exception as e:
            print(f"✗ Failed to initialize Gemini model: {e}")
            raise
    
    return _model

def get_model_with_tools(tools):
    """
    Get Gemini model instance with function calling tools
    
    Args:
        tools: List of tool definitions
    
    Returns:
        GenerativeModel: Model instance with tools
    """
    try:
        model = genai.GenerativeModel(
            'gemini-2.5-flash',
            tools=tools
        )
        print(f"✓ Gemini model with {len(tools)} tools initialized")
        return model
    except Exception as e:
        print(f"✗ Failed to initialize Gemini model with tools: {e}")
        raise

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

def generate_response_with_tools(system_prompt, user_message, tools, tool_executor):
    """
    Generate response using Gemini with function calling
    
    Args:
        system_prompt (str): System prompt with context
        user_message (str): User's message
        tools (list): List of tool definitions
        tool_executor (callable): Function to execute tool calls
        
    Returns:
        str: Generated response
    """
    try:
        # Get model with tools
        model = get_model_with_tools(tools)
        
        # Start chat with system instruction
        chat = model.start_chat(history=[])
        
        # Send message with system prompt
        full_message = f"{system_prompt}\n\nUser: {user_message}"
        response = chat.send_message(full_message)
        
        # Check if model wants to call functions
        max_iterations = 5  # Prevent infinite loops
        iteration = 0
        
        while iteration < max_iterations:
            # Check if there are function calls
            if not response.candidates[0].content.parts:
                break
            
            function_calls = []
            for part in response.candidates[0].content.parts:
                if hasattr(part, 'function_call') and part.function_call:
                    function_calls.append(part.function_call)
            
            if not function_calls:
                # No more function calls, return text response
                break
            
            # Execute function calls
            function_responses = []
            for function_call in function_calls:
                function_name = function_call.name
                function_args = dict(function_call.args)
                
                print(f"🔧 Tool call: {function_name}({function_args})")
                
                # Execute the tool
                result = tool_executor(function_name, function_args)
                
                # Create function response
                function_response = genai.protos.FunctionResponse(
                    name=function_name,
                    response={"result": result}
                )
                function_responses.append(function_response)
            
            # Send function responses back to model
            response = chat.send_message(
                genai.protos.Content(
                    parts=[genai.protos.Part(function_response=fr) for fr in function_responses]
                )
            )
            
            iteration += 1
        
        # Extract final text response
        if response.candidates and response.candidates[0].content.parts:
            for part in response.candidates[0].content.parts:
                if hasattr(part, 'text') and part.text:
                    return part.text
        
        return response.text if hasattr(response, 'text') else "Maaf, saya tidak dapat memproses permintaan Anda."
        
    except Exception as e:
        print(f"✗ Gemini generation with tools error: {e}")
        import traceback
        traceback.print_exc()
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
