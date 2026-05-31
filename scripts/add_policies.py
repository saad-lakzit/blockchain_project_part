import requests

API = "http://127.0.0.1:5000"

def add(src, dst, action, desc=""):
    r = requests.post(f"{API}/add_policy",
                      json={"src_ip": src, "dst_ip": dst, "action": action})
    print(f"  {'✅' if action=='ALLOW' else '🚫'} {src:15} → {dst:15} = {action}  {desc}")

print("=== Ajout des politiques SDN sur Blockchain ===\n")

print("── Clients → Serveurs ──")
add("10.0.0.1",  "10.0.0.10", "ALLOW", "(h1 → srv1)")
add("10.0.0.1",  "10.0.0.11", "ALLOW", "(h1 → srv2)")
add("10.0.0.2",  "10.0.0.10", "ALLOW", "(h2 → srv1)")
add("10.0.0.2",  "10.0.0.11", "ALLOW", "(h2 → srv2)")
add("10.0.0.3",  "10.0.0.10", "ALLOW", "(h3 → srv1)")

print("\n── Clients → DMZ ──")
add("10.0.0.1",  "10.0.0.20", "ALLOW", "(h1 → dmz1)")
add("10.0.0.2",  "10.0.0.20", "ALLOW", "(h2 → dmz1)")
add("10.0.0.3",  "10.0.0.21", "ALLOW", "(h3 → dmz2)")

print("\n── Attaquant BLOQUÉ ──")
add("10.0.0.99", "10.0.0.10", "BLOCK", "(att → srv1) 🚨")
add("10.0.0.99", "10.0.0.11", "BLOCK", "(att → srv2) 🚨")
add("10.0.0.99", "10.0.0.20", "BLOCK", "(att → dmz1) 🚨")
add("10.0.0.99", "10.0.0.21", "BLOCK", "(att → dmz2) 🚨")
add("10.0.0.99", "10.0.0.1",  "BLOCK", "(att → h1)   🚨")
add("10.0.0.99", "10.0.0.2",  "BLOCK", "(att → h2)   🚨")
add("10.0.0.99", "10.0.0.3",  "BLOCK", "(att → h3)   🚨")

print("\n── Isolation vers Attaquant ──")
add("10.0.0.10", "10.0.0.99", "BLOCK", "(srv1 → att)")
add("10.0.0.11", "10.0.0.99", "BLOCK", "(srv2 → att)")
add("10.0.0.20", "10.0.0.99", "BLOCK", "(dmz1 → att)")

r = requests.get(f"{API}/get_policies")
print(f"\n✅ Total politiques sur blockchain: {r.json()['count']}")
