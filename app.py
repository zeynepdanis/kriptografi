import binascii
import io
import sys
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from aes import aes_encrypt, aes_decrypt, pkcs7_pad, pkcs7_unpad
import aes
import ecdsa

# Configure Flask to serve the React app from frontend/dist
app = Flask(__name__, static_folder='frontend/dist', static_url_path='/')
CORS(app)  # Enable CORS for all routes

# Serve the React application
@app.route('/')
def serve():
    return send_from_directory(app.static_folder, 'index.html')

# Fallback for any other routes (React Router support)
@app.errorhandler(404)
def not_found(e):
    return send_from_directory(app.static_folder, 'index.html')

def pad_key(key: bytes) -> bytes:
    if len(key) < 16:
        key = key.ljust(16, b'\0')
    return key[:16]

import io
import sys
import aes

# Monkey-patch aes.print_step to capture structural data
original_print_step = aes.print_step
current_step_history = []

def custom_print_step(baslik, state, aciklama=""):
    current_step_history.append({
        'title': baslik,
        'description': aciklama,
        'matrix': [[f"{cell:02X}" for cell in row] for row in state]
    })
    original_print_step(baslik, state, aciklama)

aes.print_step = custom_print_step

@app.route('/api/encrypt', methods=['POST'])
def encrypt():
    data = request.json
    text = data.get('text', '')
    key = data.get('key', '')
    show_steps = data.get('showSteps', False)
    
    if not text or not key:
        return jsonify({'error': 'Text and key are required'}), 400
        
    try:
        text_bytes = text.encode('utf-8')
        key_bytes = pad_key(key.encode('utf-8'))
        
        padded_text = pkcs7_pad(text_bytes)
        blocks = [padded_text[i:i+16] for i in range(0, len(padded_text), 16)]
        
        ciphertext = b""
        structured_steps = []
        
        for idx, block in enumerate(blocks):
            if show_steps:
                global current_step_history
                current_step_history = []
                old_stdout = sys.stdout
                sys.stdout = io.StringIO()  # Suppress normal prints
                try:
                    ciphertext += aes_encrypt(block, key_bytes, verbose=True)
                finally:
                    sys.stdout = old_stdout
                structured_steps.append({
                    'block': idx + 1,
                    'steps': list(current_step_history)
                })
            else:
                ciphertext += aes_encrypt(block, key_bytes, verbose=False)
            
        return jsonify({
            'success': True,
            'result': ciphertext.hex().upper(),
            'steps': structured_steps if show_steps else None
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/decrypt', methods=['POST'])
def decrypt():
    data = request.json
    hex_text = data.get('text', '')
    key = data.get('key', '')
    show_steps = data.get('showSteps', False)
    
    if not hex_text or not key:
        return jsonify({'error': 'Hex text and key are required'}), 400
        
    try:
        hex_text = hex_text.replace(' ', '')
        ciphertext = bytes.fromhex(hex_text)
        
        if len(ciphertext) % 16 != 0:
            return jsonify({'error': 'Ciphertext length must be a multiple of 16 bytes'}), 400
            
        key_bytes = pad_key(key.encode('utf-8'))
        
        blocks = [ciphertext[i:i+16] for i in range(0, len(ciphertext), 16)]
        plaintext = b""
        structured_steps = []
        
        for idx, block in enumerate(blocks):
            if show_steps:
                global current_step_history
                current_step_history = []
                old_stdout = sys.stdout
                sys.stdout = io.StringIO()
                try:
                    plaintext += aes_decrypt(block, key_bytes, verbose=True)
                finally:
                    sys.stdout = old_stdout
                structured_steps.append({
                    'block': idx + 1,
                    'steps': list(current_step_history)
                })
            else:
                plaintext += aes_decrypt(block, key_bytes, verbose=False)
            
        plaintext = pkcs7_unpad(plaintext)
        
        return jsonify({
            'success': True,
            'result': plaintext.decode('utf-8', errors='replace'),
            'steps': structured_steps if show_steps else None
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

import ecdsa

@app.route('/api/ecdsa/keys', methods=['GET'])
def ecdsa_keys():
    old_stdout = sys.stdout
    sys.stdout = my_stdout = io.StringIO()
    try:
        d, Q = ecdsa.anahtar_uret()
        logs = my_stdout.getvalue()
        return jsonify({
            'success': True,
            'privateKey': hex(d)[2:],
            'publicKey': {'x': hex(Q[0])[2:], 'y': hex(Q[1])[2:]},
            'logs': logs
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        sys.stdout = old_stdout

@app.route('/api/ecdsa/sign', methods=['POST'])
def ecdsa_sign():
    data = request.json
    msg = data.get('message', '').encode('utf-8')
    d_hex = data.get('privateKey', '')
    
    if not msg or not d_hex:
        return jsonify({'error': 'Message and private key are required'}), 400
        
    old_stdout = sys.stdout
    sys.stdout = my_stdout = io.StringIO()
    try:
        d = int(d_hex, 16)
        r, s = ecdsa.imzala(msg, d)
        logs = my_stdout.getvalue()
        return jsonify({
            'success': True,
            'signature': {'r': hex(r)[2:], 's': hex(s)[2:]},
            'logs': logs
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        sys.stdout = old_stdout

@app.route('/api/ecdsa/verify', methods=['POST'])
def ecdsa_verify():
    data = request.json
    msg = data.get('message', '').encode('utf-8')
    r_hex = data.get('r', '')
    s_hex = data.get('s', '')
    qx_hex = data.get('qx', '')
    qy_hex = data.get('qy', '')
    
    if not all([msg, r_hex, s_hex, qx_hex, qy_hex]):
        return jsonify({'error': 'Message, signature (r,s) and public key (qx, qy) are required'}), 400
        
    old_stdout = sys.stdout
    sys.stdout = my_stdout = io.StringIO()
    try:
        r = int(r_hex, 16)
        s = int(s_hex, 16)
        Q = (int(qx_hex, 16), int(qy_hex, 16))
        
        valid = ecdsa.dogrula(msg, (r, s), Q)
        logs = my_stdout.getvalue()
        return jsonify({
            'success': True,
            'valid': valid,
            'logs': logs
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        sys.stdout = old_stdout

if __name__ == '__main__':
    app.run(port=5000, debug=True)
