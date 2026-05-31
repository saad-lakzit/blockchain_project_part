from flask import Flask, request, jsonify
from flask_cors import CORS
from web3 import Web3
import json, os
from flask import send_file

app = Flask(__name__)
CORS(app)

# Configuration
GANACHE_URL      = "http://127.0.0.1:8545"
CONTRACT_ADDRESS = "0xe78A0F7E598Cc8b0Bb87894B0F60dD2a88d6a8Ab"  # votre adresse
ABI_PATH =  "/home/saad/Desktop/blockchain_project/build/contracts/SDNPolicy.json"

# Connexion Web3
w3 = Web3(Web3.HTTPProvider(GANACHE_URL))
admin = w3.eth.accounts[0]

with open(ABI_PATH) as f:
    abi = json.load(f)["abi"]

contract = w3.eth.contract(
    address=Web3.to_checksum_address(CONTRACT_ADDRESS),
    abi=abi
)

@app.route('/check_policy', methods=['POST'])
def check_policy():
    """Vérifier la politique pour un flux réseau"""
    data = request.json
    src_ip = data.get('src_ip')
    dst_ip = data.get('dst_ip')
    
    action = contract.functions.checkPolicy(src_ip, dst_ip).call()
    print(f"[CHECK] {src_ip} → {dst_ip} : {action}")
    return jsonify({"action": action, "src_ip": src_ip, "dst_ip": dst_ip})

@app.route('/add_policy', methods=['POST'])
def add_policy():
    """Ajouter une politique réseau"""
    data = request.json
    tx = contract.functions.addPolicy(
        data['src_ip'], data['dst_ip'], data['action']
    ).transact({'from': admin})
    w3.eth.wait_for_transaction_receipt(tx)
    return jsonify({"status": "ok", "tx": tx.hex()})

@app.route('/report_violation', methods=['POST'])
def report_violation():
    """Enregistrer une violation sur la blockchain"""
    data = request.json
    tx = contract.functions.reportViolation(
        data['src_ip'], data['dst_ip'], data['description']
    ).transact({'from': admin})
    w3.eth.wait_for_transaction_receipt(tx)
    return jsonify({"status": "ok", "tx": tx.hex()})

@app.route('/get_policies', methods=['GET'])
def get_policies():
    """Récupérer toutes les politiques"""
    count = contract.functions.getPolicyCount().call()
    policies = []
    for i in range(count):
        p = contract.functions.policies(i).call()
        policies.append({
            "id": i,
            "srcIP": p[0],
            "dstIP": p[1],
            "action": p[2],
            "active": p[3]
        })
    return jsonify({"policies": policies, "count": count})

@app.route('/clear_policies', methods=['POST'])
def clear_policies():
    """Désactiver toutes les politiques actives"""
    count = contract.functions.getPolicyCount().call()
    disabled = 0
    for i in range(count):
        p = contract.functions.policies(i).call()
        if p[3]:  # si active
            tx = contract.functions.deactivatePolicy(i).transact({'from': admin})
            w3.eth.wait_for_transaction_receipt(tx)
            disabled += 1
    return jsonify({"status": "ok", "disabled": disabled})

@app.route('/get_violations', methods=['GET'])
def get_violations():
    """Récupérer toutes les violations"""
    count = contract.functions.getViolationCount().call()
    violations = []
    for i in range(count):
        v = contract.functions.violations(i).call()
        violations.append({
            "id": i,
            "srcIP": v[0],
            "dstIP": v[1],
            "description": v[2],
            "handled": v[4]
        })
    return jsonify({"violations": violations})

@app.route('/get_audit_logs', methods=['GET'])
def get_audit_logs():
    count = contract.functions.getAuditLogCount().call()
    logs = []
    for i in range(count):
        action, srcIP, dstIP, executedBy, timestamp = \
            contract.functions.getAuditLog(i).call()
        logs.append({
            "id":         i,
            "action":     action,
            "srcIP":      srcIP,
            "dstIP":      dstIP,
            "executedBy": executedBy,
            "timestamp":  timestamp
        })
    return jsonify({"logs": logs, "count": count})

@app.route('/status', methods=['GET'])
def status():
    return jsonify({
        "connected": w3.is_connected(),
        "block": w3.eth.block_number,
        "contract": CONTRACT_ADDRESS
    })
@app.route('/dashboard')
def dashboard():
    return send_file('dashboard.html')
if __name__ == '__main__':
    print(f"✅ Blockchain connectée: {w3.is_connected()}")
    print(f"✅ Contrat: {CONTRACT_ADDRESS}")
    print(f"🚀 API démarrée sur 0.0.0.0:5000")
    # Écouter sur toutes les interfaces (accessible depuis hemant)
    app.run(host='0.0.0.0', port=5000, debug=True)
