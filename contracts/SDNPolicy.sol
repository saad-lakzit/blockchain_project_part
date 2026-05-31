// SPDX-License-Identifier: MIT
pragma solidity ^0.8.0;

contract SDNPolicy {

    address public admin;

    // ─── Structures ───────────────────────────────────────────────
    struct Policy {
        string srcIP;
        string dstIP;
        string action;      // "ALLOW" ou "BLOCK"
        bool active;
        uint256 timestamp;
    }

    struct Violation {
        string srcIP;
        string dstIP;
        string description;
        uint256 timestamp;
        bool handled;
    }

    struct AuditLog {
        string action;
        string srcIP;
        string dstIP;
        address executedBy;
        uint256 timestamp;
    }

    // ─── Stockage ─────────────────────────────────────────────────
    Policy[]    public policies;
    Violation[] public violations;
    AuditLog[]  public auditLogs;

    // ─── Événements ───────────────────────────────────────────────
    event PolicyAdded(uint256 indexed id, string srcIP, string dstIP, string action);
    event ViolationDetected(uint256 indexed id, string srcIP, string dstIP);
    event PolicyEnforced(uint256 indexed policyId, string enforcedAction);
    event PolicyUpdated(uint256 indexed id, string oldAction, string newAction);
    event AuditLogAdded(string action, string srcIP, string dstIP, address executedBy);

    // ─── Modificateur ─────────────────────────────────────────────
    modifier onlyAdmin() {
        require(msg.sender == admin, "Non autorise");
        _;
    }

    // ─── Constructeur ─────────────────────────────────────────────
    constructor() {
        admin = msg.sender;
    }

    // ─── Fonction interne : audit trail ───────────────────────────
    function _logAction(
        string memory _action,
        string memory _src,
        string memory _dst
    ) internal {
        auditLogs.push(AuditLog({
            action:     _action,
            srcIP:      _src,
            dstIP:      _dst,
            executedBy: msg.sender,
            timestamp:  block.timestamp
        }));
        emit AuditLogAdded(_action, _src, _dst, msg.sender);
    }

    // ─── Ajouter une politique réseau ─────────────────────────────
    function addPolicy(
        string memory _srcIP,
        string memory _dstIP,
        string memory _action
    ) public onlyAdmin returns (uint256) {
        policies.push(Policy({
            srcIP:     _srcIP,
            dstIP:     _dstIP,
            action:    _action,
            active:    true,
            timestamp: block.timestamp
        }));
        uint256 id = policies.length - 1;
        emit PolicyAdded(id, _srcIP, _dstIP, _action);
        _logAction(
            string(abi.encodePacked("POLICY_ADDED:", _action)),
            _srcIP,
            _dstIP
        );
        return id;
    }

    // ─── Modifier une politique existante ─────────────────────────
    function updatePolicy(
        uint256 _id,
        string memory _newAction
    ) public onlyAdmin {
        require(_id < policies.length, "ID invalide");
        string memory oldAction = policies[_id].action;
        policies[_id].action = _newAction;
        emit PolicyUpdated(_id, oldAction, _newAction);
        _logAction(
            string(abi.encodePacked("POLICY_UPDATED:", oldAction, "->", _newAction)),
            policies[_id].srcIP,
            policies[_id].dstIP
        );
    }

    // ─── Signaler une violation (appelé par le contrôleur SDN) ────
    function reportViolation(
        string memory _srcIP,
        string memory _dstIP,
        string memory _description
    ) public returns (uint256) {
        violations.push(Violation({
            srcIP:       _srcIP,
            dstIP:       _dstIP,
            description: _description,
            timestamp:   block.timestamp,
            handled:     false
        }));
        uint256 id = violations.length - 1;
        emit ViolationDetected(id, _srcIP, _dstIP);
        _logAction("VIOLATION_DETECTED", _srcIP, _dstIP);
        return id;
    }

    // ─── Vérifier quelle action appliquer pour un flux ────────────
    function checkPolicy(
        string memory _srcIP,
        string memory _dstIP
    ) public view returns (string memory) {
        for (uint i = 0; i < policies.length; i++) {
            if (policies[i].active) {
                if (
                    keccak256(bytes(policies[i].srcIP)) == keccak256(bytes(_srcIP)) &&
                    keccak256(bytes(policies[i].dstIP)) == keccak256(bytes(_dstIP))
                ) {
                    return policies[i].action;
                }
            }
        }
        return "ALLOW";  // par défaut
    }

    // ─── Marquer une violation comme traitée ──────────────────────
    function resolveViolation(uint256 _id) public onlyAdmin {
        require(_id < violations.length, "ID invalide");
        violations[_id].handled = true;
        emit PolicyEnforced(_id, "RESOLVED");
        _logAction(
            "VIOLATION_RESOLVED",
            violations[_id].srcIP,
            violations[_id].dstIP
        );
    }

    // ─── Désactiver une politique ─────────────────────────────────
    function deactivatePolicy(uint256 _id) public onlyAdmin {
        require(_id < policies.length, "ID invalide");
        policies[_id].active = false;
        _logAction(
            "POLICY_DEACTIVATED",
            policies[_id].srcIP,
            policies[_id].dstIP
        );
    }

    // ─── Getters : compteurs ──────────────────────────────────────
    function getPolicyCount() public view returns (uint256) {
        return policies.length;
    }

    function getViolationCount() public view returns (uint256) {
        return violations.length;
    }

    function getAuditLogCount() public view returns (uint256) {
        return auditLogs.length;
    }

    // ─── Getter : détail d'un audit log ──────────────────────────
    function getAuditLog(uint256 _id) public view returns (
        string memory action,
        string memory srcIP,
        string memory dstIP,
        address executedBy,
        uint256 timestamp
    ) {
        require(_id < auditLogs.length, "ID invalide");
        AuditLog memory log = auditLogs[_id];
        return (
            log.action,
            log.srcIP,
            log.dstIP,
            log.executedBy,
            log.timestamp
        );
    }
}
   
