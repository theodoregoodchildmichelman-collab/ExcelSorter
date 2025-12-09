def get_custom_css():
    return """
    <style>
        /* Global Font & Colors */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
        
        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }
        
        /* Card Style */
        .stCard {
            background-color: #ffffff;
            padding: 1.5rem;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            margin-bottom: 1rem;
            border: 1px solid #e0e0e0;
        }
        
        /* Metric Container */
        div[data-testid="stMetric"] {
            background-color: #f8f9fa;
            padding: 1rem;
            border-radius: 8px;
            border: 1px solid #eee;
        }
        
        /* Headers */
        h1, h2, h3 {
            color: #1f2937;
        }
        
        /* Sidebar */
        section[data-testid="stSidebar"] {
            background-color: #f3f4f6;
        }
        
        /* Custom Button */
        .stButton button {
            background-color: #4f46e5;
            color: white;
            border-radius: 6px;
            font-weight: 600;
            border: none;
            transition: background-color 0.2s;
        }
        .stButton button:hover {
            background-color: #4338ca;
        }
        
        /* Success Message */
        .stSuccess {
            background-color: #d1fae5;
            color: #065f46;
        }
        
        /* Warning Message */
        .stWarning {
            background-color: #fef3c7;
            color: #92400e;
        }
    </style>
    """

def apply_custom_css(st):
    st.markdown(get_custom_css(), unsafe_allow_html=True)
