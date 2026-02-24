from flask import Flask, request, jsonify, session, send_from_directory
import random
import string
import time
import os
import names
import requests
from functools import wraps

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Colors (for console output only)
rd = '\033[00;31m'
gn = '\033[00;32m'
lgn = '\033[01;32m'
yw = '\033[01;33m'
lrd = '\033[01;31m'
be = '\033[94m'
pe = '\033[01;35m'
cn = '\033[00;36m'
k = '\033[90m'
g = '\033[38;5;130m'
true = f'{rd}[{lgn}+{rd}]{gn} '
false = f'{rd}[{lrd}-{rd}] '

proxies = None

def get_random_ipv4():
    return f"{random.randint(1,223)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,225)}"

def get_headers(Country, Language):
    while True:
        try:
            an_agent = f'Mozilla/5.0 (Linux; Android {random.randint(9,13)}; {"".join(random.choices(string.ascii_uppercase, k=3))}{random.randint(111,999)}) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/111.0.0.0 Mobile Safari/537.36'
            fake_ip = get_random_ipv4()

            res = requests.get("https://www.facebook.com/",
                               headers={'user-agent': 'Mozilla/5.0', 'X-Forwarded-For': fake_ip},
                               proxies=proxies, timeout=30)
            js_datr = res.text.split('["_js_datr","')[1].split('",')[0]

            r = requests.get('https://www.instagram.com/api/v1/web/accounts/login/ajax/',
                             headers={'user-agent': an_agent, 'X-Forwarded-For': get_random_ipv4()},
                             proxies=proxies, timeout=30).cookies

            headers1 = {
                'authority': 'www.instagram.com',
                'accept': 'text/html,application/xhtml+xml',
                'accept-language': f'{Language}-{Country},en-US;q=0.8,en;q=0.7',
                'cookie': f'dpr=3; csrftoken={r.get("csrftoken")}; mid={r.get("mid")}; ig_nrcb=1; ig_did={r.get("ig_did")}; datr={js_datr}',
                'user-agent': an_agent,
                'x-forwarded-for': get_random_ipv4()
            }

            response1 = requests.get('https://www.instagram.com/', headers=headers1, proxies=proxies, timeout=30)
            appid = response1.text.split('APP_ID":"')[1].split('"')[0]
            rollout = response1.text.split('rollout_hash":"')[1].split('"')[0]

            headers = {
                'authority': 'www.instagram.com',
                'accept': '*/*',
                'accept-language': f'{Language}-{Country},en-US;q=0.8,en;q=0.7',
                'content-type': 'application/x-www-form-urlencoded',
                'cookie': headers1['cookie'],
                'origin': 'https://www.instagram.com',
                'referer': 'https://www.instagram.com/accounts/signup/email/',
                'user-agent': an_agent,
                'x-csrftoken': r.get("csrftoken"),
                'x-ig-app-id': str(appid),
                'x-instagram-ajax': str(rollout),
                'x-web-device-id': r.get("ig_did"),
                'x-forwarded-for': get_random_ipv4()
            }

            return headers
        except Exception as E:
            print(f'{false}Error in Connection: {E}')
            continue

def Get_UserName(Headers, Name, Email):
    try:
        Headers = {**Headers, "referer": 'https://www.instagram.com/accounts/signup/birthday/'}
        Headers['x-forwarded-for'] = get_random_ipv4()

        data = {'email': Email, 'name': Name + str(random.randint(1, 99))}
        response = requests.post(
            'https://www.instagram.com/api/v1/web/accounts/username_suggestions/',
            headers=Headers, data=data, proxies=proxies, timeout=30
        )
        if 'status":"ok' in response.text:
            return random.choice(response.json()['suggestions'])
        else:
            return None
    except Exception as E:
        print(f'{false}Error in Set Username! {E}')
        return None

def Send_SMS(Headers, Email):
    try:
        Headers['x-forwarded-for'] = get_random_ipv4()
        mid = Headers['cookie'].split('mid=')[1].split(';')[0]
        data = {'device_id': mid, 'email': Email}
        response = requests.post(
            'https://www.instagram.com/api/v1/accounts/send_verify_email/',
            headers=Headers, data=data, proxies=proxies, timeout=30
        )
        return response.text
    except Exception as E:
        print(f'{false}Error In Send Code! {E}')
        return None

def Validate_Code(Headers, Email, Code):
    try:
        Headers = {**Headers, "referer": 'https://www.instagram.com/accounts/signup/emailConfirmation/'}
        Headers['x-forwarded-for'] = get_random_ipv4()

        mid = Headers['cookie'].split('mid=')[1].split(';')[0]
        data = {'code': Code, 'device_id': mid, 'email': Email}
        response = requests.post(
            'https://www.instagram.com/api/v1/accounts/check_confirmation_code/',
            headers=Headers, data=data, proxies=proxies, timeout=30
        )
        return response
    except Exception as E:
        print(f'{false}Invalid Code {E}')
        return None

def Create_Acc(Headers, Email, SignUpCode):
    try:
        firstname = names.get_first_name()
        UserName = Get_UserName(Headers, firstname, Email)
        if not UserName:
            return {"error": "Failed to generate username"}
        
        Password = firstname.strip() + '@' + str(random.randint(111, 999))

        Headers = {**Headers, "referer": 'https://www.instagram.com/accounts/signup/username/'}
        Headers['x-forwarded-for'] = get_random_ipv4()

        data = {
            'enc_password': f'#PWD_INSTAGRAM_BROWSER:0:{round(time.time())}:{Password}',
            'email': Email,
            'username': UserName,
            'first_name': firstname,
            'month': random.randint(1, 12),
            'day': random.randint(1, 28),
            'year': random.randint(1990, 2001),
            'client_id': Headers['cookie'].split('mid=')[1].split(';')[0],
            'tos_version': 'row',
            'force_sign_up_code': SignUpCode,
        }

        response = requests.post(
            'https://www.instagram.com/api/v1/web/accounts/web_create_ajax/',
            headers=Headers, data=data, proxies=proxies, timeout=30
        )
        
        if '"account_created":true' in response.text:
            result = {
                "success": True,
                "username": UserName,
                "password": Password,
                "sessionid": response.cookies.get('sessionid'),
                "csrftoken": response.cookies.get('csrftoken'),
                "ds_user_id": response.cookies.get('ds_user_id'),
                "ig_did": response.cookies.get('ig_did'),
                "rur": response.cookies.get('rur'),
                "mid": Headers['cookie'].split('mid=')[1].split(';')[0],
                "datr": Headers['cookie'].split('datr=')[1]
            }
            return result
        else:
            return {"error": f"Account not created! Response: {response.text}"}
    except Exception as E:
        return {"error": f"Error in Create Account! {E}"}

# API Endpoints
@app.route('/')
def home():
    return jsonify({
        "status": "online",
        "message": "Instagram Account Creator API",
        "endpoints": {
            "/init": "POST - Initialize session and get headers",
            "/send-code": "POST - Send verification code to email",
            "/verify-code": "POST - Verify the code and create account",
            "/ui": "GET - Web interface for account creation"
        }
    })

@app.route('/ui')
@app.route('/index.html')
def serve_ui():
    return send_from_directory('.', 'index.html')

@app.route('/init', methods=['POST'])
def initialize():
    """Initialize session and get headers"""
    data = request.get_json()
    country = data.get('country', 'US')
    language = data.get('language', 'en')
    
    try:
        headers = get_headers(country, language)
        session['headers'] = headers
        session['email'] = data.get('email')
        
        return jsonify({
            "success": True,
            "message": "Session initialized successfully",
            "cookies": {
                "mid": headers['cookie'].split('mid=')[1].split(';')[0],
                "csrftoken": headers['x-csrftoken']
            }
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/send-code', methods=['POST'])
def send_code():
    """Send verification code to email"""
    data = request.get_json()
    email = data.get('email')
    
    if not email:
        return jsonify({"error": "Email is required"}), 400
    
    try:
        headers = get_headers('US', 'en')
        session['headers'] = headers
        session['email'] = email
        
        response = Send_SMS(headers, email)
        
        if response and 'email_sent":true' in response:
            return jsonify({
                "success": True,
                "message": "Verification code sent to your email",
                "note": "Check your email for the 6-digit code"
            })
        else:
            return jsonify({"error": "Failed to send verification code"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/verify-code', methods=['POST'])
def verify_and_create():
    """Verify the code and create account"""
    data = request.get_json()
    email = data.get('email')
    code = data.get('code')
    
    if not email or not code:
        return jsonify({"error": "Email and code are required"}), 400
    
    try:
        headers = session.get('headers')
        if not headers:
            headers = get_headers('US', 'en')
        
        validation_response = Validate_Code(headers, email, code)
        
        if validation_response and 'status":"ok' in validation_response.text:
            signup_code = validation_response.json().get('signup_code')
            
            result = Create_Acc(headers, email, signup_code)
            
            if "error" in result:
                return jsonify(result), 400
            
            formatted_response = {
                "success": True,
                "message": "Account created successfully!",
                "account_details": {
                    "UserName": result["username"],
                    "PassWord": result["password"],
                    "Sessionid": result["sessionid"],
                    "Csrftoken": result["csrftoken"],
                    "Ds_user_id": result["ds_user_id"],
                    "Ig_did": result["ig_did"],
                    "Rur": result["rur"],
                    "Mid": result["mid"],
                    "Datr": result["datr"]
                }
            }
            
            print(f"""
{true}UserName: {result["username"]}
{true}PassWord: {result["password"]}
{true}Sessionid: {result["sessionid"]}
{true}Csrftoken: {result["csrftoken"]}
{true}Ds_user_id: {result["ds_user_id"]}
{true}Ig_did: {result["ig_did"]}
{true}Rur: {result["rur"]}
{true}Mid: {result["mid"]}
{true}Datr: {result["datr"]}""")
            
            return jsonify(formatted_response)
        else:
            error_msg = "Invalid verification code" 
            if validation_response:
                error_msg = f"Validation failed: {validation_response.text}"
            return jsonify({"error": error_msg}), 400
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# For local development
if __name__ == '__main__':
    app.run(debug=True, port=5000)