from flask import Flask, request, jsonify
from PIL import Image
from langchain_openai import ChatOpenAI
import json
import io
import pytesseract
from dotenv import load_dotenv
import os

load_dotenv()

openrouter_api_key = os.getenv("OPENROUTER_API_KEY")

app = Flask(__name__)

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

@app.route('/')
def home():
    return '''
    <h2>Upload Invoice</h2>
    <form action="/details" method="post" enctype="multipart/form-data">
        <input type="file" name="file">
        <button type="submit">Extract</button>
    </form>
    '''

def extract_text_from_file(file):
    try:
        file_bytes = file.read()
        image = Image.open(io.BytesIO(file_bytes))
        gray_image = image.convert('L')
        extracted_text = pytesseract.image_to_string(gray_image).strip()
        return extracted_text
    except Exception as e:
        print(f"Error extracting text: {str(e)}")
        raise e

@app.route('/details', methods=['POST'])
def details():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    try:
        file = request.files['file']

        if file.filename == '':
            return jsonify({"error": "No file selected"}), 400

        extracted_text = extract_text_from_file(file)

        if not extracted_text:
            return jsonify({"error": "No text could be extracted from the image"}), 400

        llm = ChatOpenAI(
            model="google/gemini-2.0-flash-001",
            api_key=openrouter_api_key,
            base_url="https://openrouter.ai/api/v1",
            temperature=0.3,
        )

        prompt = f"""
You are an invoice information extractor.
Extract the invoice information from the text below and return ONLY valid JSON.

Invoice text:
{extracted_text}
"""

        response = llm.invoke(prompt)
        result = response.content.strip()
        result = result.replace("```json", "").replace("```", "").strip()

        json_data = json.loads(result)
        return jsonify(json_data)

    except json.JSONDecodeError as e:
        return jsonify({"error": f"Invalid JSON response from AI: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"error": f"Error processing invoice: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(debug=True)