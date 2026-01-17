

## Table of Contents

1. [Introduction](#introduction)
2. [Description](#description)
3. [Setup](#setup)
4. [License](#license)

## Introduction

Playground repository with implementation of various cryptographic primitives and algorithms, together with minimal examples of usage.
Implementations are divided thematically into four catalogues: AES, asymmetric, Hash, quantum; listed below.

Each of the algorithms has an example application in the notebook.

## Description

**Symmetric algorithms**

* DES - Data Encryption Standard is coding and decoding is implemented step by step in separate notebook due to multiple hard-coded elements
* AES - Advanced Encryption Standard (AES) is divided into three stages: implementation of operations in Galois field (advanced_encryption_standard/galois_field),
encryption of 128 bit chunk of message (advanced_encryption_standard/AES_cypher.py) and AES encryption of entire files in various modes (advanced_encryption_standard/AES.py)    
* Additionally an implementation of Padding Oracle attack (advanced_encryption_standard/padding_oracle.py) for AES encryption in Cipher Block Chain mode is implemented

**Asymmetric algorithms (asymmetric)**

* RSA - Rivest–Shamir–Adleman algorithm for asymmetric encryption (rsa.py)
* ECDH - Elliptic Curve Diffie-Hellman algorithm for key encapsulation (ecdh.py) utilizing algebra on discrete elliptic curves (eliplic_curve.py)
* Oblivious Transfer - Bellare-Micali oblivious transfer implementation is semi-honest scenario (oblivious_transfer.py), which aim to send one of two messages such that the sender does not know which message was obtained and the reader what is the content of other message. 
Based on elliptic curves as well (eliplic_curve.py)

**Hash function primitives (Hash)**

Primitives based on hash function such as HMAC (hash-based message authentication code), or digital signature. As well as hash collision finder based on Floyd's algorithm

**Quantum algorithms (quantum)**

Implementation of quantum algorithm with qiskit,
which can be performed on IBM quantum computer or simulated on artificial backends with set noise levels.
 .

* Grover's algorithm (grover_algorithm.py) for finding distinguished element, or elements in sublinear (square root) time using black-box oracle.
Theoretically might be potentially useful for finding secret keys, in simplest scenario by brute force.
* Shor's algorithm (shor_algorithm.py) for factoring integer $N$ in time polynomial in $log(N)$, 
which can be used to crack public key asymmetric cryptography schemes like RSA, or Elliptic Curve Diffie-Hellman (after modifications)


## Setup

To use this repository, follow these steps:

1. Clone this repository:

   ```bash
   git clone https://github.com/RafalBistron/cryptography
   ```

2. Install the required dependencies. It is recommended to create a virtual environment:

   ```bash
   cd cryptography
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. create or update .env file with IBM API key:
```API_KEY = "your_api_key"```

4. Run jupyter notebook:

   ```bash
   jupyter notebook
   ```

## License

This repository is licensed under the MIT License. Feel free to use the code and notebook for your educational and personal projects.