<div align="center">

# 🛡️ Zero-Trust Autonomous Campus & SecOps Architecture
### Enterprise High-Availability Network Access Control (NAC) & Automated Threat Containment

[![CI/CD Validation](https://github.com)](https://github.com)
![HPE Aruba ClearPass](https://shields.io)
![Zero Trust](https://shields.io)
![Automation](https://shields.io)
![Cloud Identity](https://shields.io)

*Eliminating legacy passwords, static VLANs, and manual incident response across multi-vendor enterprise campus networks.*

[🏗️ Architecture](#-system-architecture) • [💼 Business Impact](#-executive-summary--business-impact) • [🚀 Key Capabilities](#-core-engineering-pillars) • [📸 Live Validation](#-validation--telemetry-proof)

</div>

---

## 💼 Executive Summary & Business Impact

| Enterprise Challenge | Architectural Solution Implemented | Measurable Impact |
| :--- | :--- | :--- |
| **Manual Switch Provisioning** | Zero-touch "Colorless Ports" with dynamic DURs & dACLs | **90% faster** edge switch deployment & zero VLAN misconfigurations |
| **Password & Phishing Risks** | Passwordless **EAP-TLS** certificates + real-time **Intune MDM** posture | Blocks unencrypted or non-compliant devices before LAN access |
| **Slow Breach Containment** | Closed-loop **SIEM → ClearPass API → RADIUS CoA** port bounce | Cuts lateral movement containment from **hours to |OAuth2 REST API| Pub
        Entra[Microsoft Entra ID & Intune] <-->|MDM Compliance & SCEP| Pub
        Entra <-->|MDM Compliance & SCEP| Sub
    end

    subgraph ClearPass_Cluster ["2. ClearPass High-Availability Cluster"]
        Pub[(CPPM-PUB-01: Master / Publisher\n10.10.50.5)]
        Sub[(CPPM-SUB-01: Slave / Subscriber\n10.10.50.6)]
        Pub <==>|Encrypted DB Replication & Insight Sync| Sub
    end

    subgraph Access_Layer ["3. Multi-Vendor Colorless Edge"]
        SW1[ArubaOS-CX Switch\n10.10.1.10]
        SW2[Cisco IOS-XE Switch\n10.10.1.11]
        SW1 -->|Primary 802.1X / TACACS+| Sub
        SW1 -.->|Failover Auth / CoA| Pub
        SW2 -->|Primary 802.1X / TACACS+| Sub
        SW2 -.->|Failover Auth / CoA| Pub
    end

    subgraph SecOps_Loop ["4. Endpoints & Automated SOAR Containment"]
        Client[Corporate Laptop / IoT] -->|EAP-TLS / MAB| SW1
        Admin[Network Engineer] -->|SSH + MFA| SW1
        SW1 -->|Syslog / Telemetry| SIEM[Wazuh SIEM / NGFW\n10.10.50.20]
        SIEM -->|Threat Webhook -> API CoA| Pub
    end
```

---

## 🚀 Core Engineering Pillars

### 1. High-Availability Master/Slave Cluster (`ansible-iac/`)
* **Publisher (`10.10.50.5`):** Central source of truth for configuration writes, PKI certificate issuance, and SOAR endpoint attribute updates.
* **Subscriber (`10.10.50.6`):** Serves live RADIUS and TACACS+ authentication requests from edge switches with automatic failover to the Publisher.
* **Automated Provisioning:** Ansible playbooks authenticate via OAuth2 to push Network Access Devices (NADs) onto the Publisher and verify replication on the Subscriber.

### 2. Passwordless Cloud NAC & Posture Assessment (`clearpass-policies/`)
* Endpoints authenticate via **EAP-TLS** client certificates (eliminating MSCHAPv2/PEAP credential theft).
* ClearPass queries **Microsoft Intune** in real time during the RADIUS handshake to verify OS patch compliance and disk encryption before granting corporate VLAN access.

### 3. Multi-Vendor "Colorless" Edge Ports (`switch-configs/`)
* Standardized interface templates across **ArubaOS-CX** and **Cisco IOS-XE** supporting Multi-Auth `802.1X` and `MAB`.
* Dynamically assigns **Downloadable User Roles (DURs)** and **dACLs** based on DHCP/LLDP profiling.

### 4. TACACS+ Infrastructure Hardening (`clearpass-policies/`)
* Enforces granular Role-Based Access Control (RBAC) with MFA for network administrators (`Tier-1 Helpdesk` vs `Tier-3 Core Architect`).

### 5. Closed-Loop SOAR Threat Quarantine (`secops-soar/`)
* Integrates **Wazuh SIEM / Firewall** alerts with ClearPass via Python REST API webhooks to flag compromised hosts and trigger an immediate **RADIUS CoA** port bounce into `VLAN 999`.

---

## 🛠️ Tech Stack & Lab Bill of Materials
* **NAC & Policy Engine:** HPE Aruba ClearPass Policy Manager (6.11+ Publisher/Subscriber Cluster)
* **Switching & Routing:** ArubaOS-CX, Cisco IOS-XE (`802.1X`, `MAB`, `RADIUS CoA`, `DUR`, `dACL`, `TACACS+`)
* **Automation & CI/CD:** Ansible, Python 3 (`requests`), GitHub Actions (`xmllint`, `ansible-playbook --syntax-check`, `flake8`)
* **Identity & SecOps:** Microsoft Entra ID, Microsoft Intune, Wazuh SIEM / NGFW
