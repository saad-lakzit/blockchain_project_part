import requests
import time

API = "http://127.0.0.1:5000"

def test(description, src, dst, expected):
    r = requests.post(f"{API}/check_policy",
                      json={"src_ip": src, "dst_ip": dst})
    action = r.json()["action"]
    ok = "✅" if action == expected else "❌"
    print(f"{ok} {description}: {src}→{dst} = {action} (attendu: {expected})")

print("=== SCÉNARIO DE TEST COMPLET ===\n")

# Ajouter politiques
requests.post(f"{API}/add_policy", json={"src_ip":"10.0.0.1","dst_ip":"10.0.0.3","action":"BLOCK"})
requests.post(f"{API}/add_policy", json={"src_ip":"10.0.0.1","dst_ip":"10.0.0.2","action":"ALLOW"})
requests.post(f"{API}/add_policy", json={"src_ip":"10.0.0.2","dst_ip":"10.0.0.3","action":"ALLOW"})

print("--- Test des politiques ---")
test("H1 → H3 doit être BLOQUÉ", "10.0.0.1", "10.0.0.3", "BLOCK")
test("H1 → H2 doit être AUTORISÉ", "10.0.0.1", "10.0.0.2", "ALLOW")
test("H2 → H3 doit être AUTORISÉ", "10.0.0.2", "10.0.0.3", "ALLOW")
test("Flux inconnu = ALLOW par défaut", "10.0.0.9", "10.0.0.8", "ALLOW")

# Simuler violations
print("\n--- Simulation de violations ---")
requests.post(f"{API}/report_violation", json={
    "src_ip": "10.0.0.1",
    "dst_ip": "10.0.0.3",
    "description": "Tentative d'accès non autorisé détectée par Faucet"
})
requests.post(f"{API}/report_violation", json={
    "src_ip": "10.0.0.1",
    "dst_ip": "10.0.0.3",
    "description": "Deuxième tentative - attaque possible"
})

# Résumé final
p = requests.get(f"{API}/get_policies").json()
v = requests.get(f"{API}/get_violations").json()
s = requests.get(f"{API}/status").json()

print(f"\n=== RÉSUMÉ ===")
print(f"Bloc blockchain actuel : {s['block']}")
print(f"Politiques enregistrées: {p['count']}")
print(f"Violations enregistrées: {len(v['violations'])}")
print(f"Contrat               : {s['contract']}")
print("\n✅ Scénario terminé — vérifiez le dashboard !")
