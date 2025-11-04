# Intelligent OSINT Framework

This project is an asynchronous, engine-based OSINT framework designed to automate and correlate data gathering for security investigations. It follows a "Thinking Engine" philosophy, where the system automatically pivots between different data entities, rather than a "Dumb Menu" approach that requires manual intervention.

## Core Concepts

- **Entity**: An atomic piece of data (e.g., Domain, IPAddress, Username).
- **Transform**: A module that takes one Entity as input and produces zero or more new Entities.
- **Engine**: The core asynchronous loop that orchestrates the execution of Transforms.
- **Pivoting**: The automated process of taking an output Entity from one Transform and using it as the input for another.

## Installation

### 1. Python Dependencies

First, install the required Python libraries:

```bash
pip install -r requirements.txt
```

### 2. External Tools (PATH)

Some tools need to be installed and available in your system's `PATH`.

#### Nmap & WhatWeb

```bash
sudo apt update && sudo apt install nmap whatweb -y
```

#### theHarvester

This tool is installed via pip (included in `requirements.txt`).

### 3. External Tools (Cloned)

Other tools are cloned directly into the `tools/` directory to ensure they are self-contained.

```bash
# Sublist3r
git clone https://github.com/aboul3la/Sublist3r.git tools/sublist3r

# Sherlock
git clone https://github.com/sherlock-project/sherlock.git tools/sherlock

# DnsRecon
git clone https://github.com/darkoperator/dnsrecon.git tools/dnsrecon
pip install -r tools/dnsrecon/requirements.txt
```

## Usage

To start the framework, run `main.py`:

```bash
python3 main.py
```

You will be presented with a mandatory ethical warning, after which you can select the initial entity type and value to begin the investigation.

## Ethical Warning

This tool performs active scanning and can be detected by the target. Only use it on systems for which you have explicit, written permission. Unauthorized scanning is illegal.
