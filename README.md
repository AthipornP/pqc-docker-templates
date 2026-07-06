# Post-Quantum Cryptography (PQC) Docker Templates

This repository contains Dockerfiles and templates designed to compile and configure runtime environments that natively support **Post-Quantum Cryptography (PQC)** using **OpenSSL 3.4.0** and the **Open Quantum Safe (OQS) provider**.

คลังเทมเพลตนี้ประกอบด้วย Dockerfile และโค้ดตัวอย่างสำหรับสร้างสภาพแวดล้อมรันไทม์ที่รองรับ **Post-Quantum Cryptography (PQC)** โดยใช้ **OpenSSL 3.4.0** ร่วมกับปลั๊กอิน **oqs-provider** สำหรับการเขียนโปรแกรมในระบบความมั่นคงยุคหลังควอนตัม

---

## 📂 Repository Structure

```text
├── node/
│   ├── Dockerfile         # Dockerfile for Node.js PQC
│   └── test_pqc.js        # Node.js connection test script
├── python/
│   ├── Dockerfile         # Dockerfile for Python PQC
│   ├── requirements.txt   # Python packages (Django, requests)
│   └── app.py             # Single-file Django PQC test app
└── README.md
```

---

## 🚀 How PQC is Enabled in These Images

Both Dockerfiles utilize a **Multi-stage build** process:
1. **Stage 1 (Build):** Installs compiler tools, compiles `liboqs` (the PQC library), builds `OpenSSL` from source, compiles and installs the `oqs-provider` module, and builds Node.js/Python linking to the new OpenSSL libs.
2. **Stage 2 (Production):** Extracts only the compiled runtime bin files into a clean Ubuntu image. 
3. **Late PQC Locking (Best Practice):** The configurations to restrict OpenSSL to PQC-only (`mlkem768` and `p384_mlkem768`) are applied at the very end of the Dockerfile. This prevents package managers like `pip` and `npm` from experiencing TLS handshake failures when downloading dependencies from public registries (such as PyPI or npmjs) which do not yet support PQC.

---

## 🐍 Python PQC Quick Start

### 1. Build the Python PQC Image
```bash
cd python
docker build -t python-pqc .
```

### 2. Run the Django PQC Test App
```bash
docker run -d -p 8080:8080 --name python-pqc-test python-pqc python3 app.py runserver 0.0.0.0:8080
```
Open your browser and navigate to **http://localhost:8080/** to verify the connection to the PQC-only server.

---

## 🟢 Node.js PQC Quick Start

### 1. Build the Node.js PQC Image
```bash
cd node
docker build -t node-pqc .
```

### 2. Run the Node.js Connection Test
```bash
docker run --rm -it -v $(pwd):/app node-pqc node test_pqc.js
```
This runs a script that checks default TLS connections vs. PQC-enforced connections.

---

## 🛡️ Mandated Algorithms

By default, the OpenSSL config within these images restricts default TLS 1.3 Key Exchange groups to:
*   **`mlkem768`**: Pure Post-Quantum Cryptography key encapsulation (Module-Lattice-Based Key Encapsulation Mechanism).
*   **`p384_mlkem768`**: Hybrid key exchange (Classic Elliptic Curve P-384 + ML-KEM-768).

---

*Created by AthipornP. Licensed under MIT License.*
