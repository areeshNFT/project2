from flask import Flask, request, jsonify
import subprocess
import os

app = Flask(__name__)

@app.route('/webhook', methods=['POST'])
def webhook():
    data = request.json
    print(f"Received alert: {data}")
    
    # Check if it's a notification about Nginx being down
    if data['status'] == 'firing' and 'NginxDown' in str(data):
        print("Nginx is down! Triggering Ansible playbook...")
        
        # Run the Ansible playbook
        try:
            result = subprocess.run([
                'ansible-playbook', 
                '/mnt/d/self/ansible/restart-nginx.yml',  # Full path on host 
                '-i', '/mnt/d/self/scripts/inventory.ini'
            ], capture_output=True, text=True, timeout=300)
            
            print(f"Ansible playbook output: {result.stdout}")
            if result.stderr:
                print(f"Ansible errors: {result.stderr}")
                
        except subprocess.TimeoutExpired:
            print("Ansible playbook timed out")
        except Exception as e:
            print(f"Error running Ansible: {e}")
    
    return jsonify({'status': 'success'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)