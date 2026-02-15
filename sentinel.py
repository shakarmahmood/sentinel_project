import subprocess
import time
import re
import ollama
from colorama import Fore, init, Style

init(autoreset=True)

CONTAINER_NAME = "victim_server"
MODEL = "llama3.2"
MAX_RETRIES = 3
failed_attempts = {} 

def block_ip(ip):
    print(Fore.RED + Style.BRIGHT + f"\n[!!!] EXECUTING FIREWALL BLOCK ON: {ip}")
    try:
    
        subprocess.run([
            "docker", "exec", "-u", "root", CONTAINER_NAME, 
            "iptables", "-A", "INPUT", "-s", ip, "-j", "DROP"
        ], check=True)
        print(Fore.GREEN + f"[+] SUCCESS: IP {ip} is now blocked inside the container.")
    except Exception as e:
        print(Fore.RED + f"[-] Error blocking IP: {e}")
        
def analyze_with_ai(log_line):
   
    prompt = f"Analyze this log and answer ONLY with the word 'THREAT' if it's a failed password attempt, otherwise 'SAFE': {log_line}"
    try:
        response = ollama.chat(model=MODEL, messages=[{'role': 'user', 'content': prompt}])
        return response['message']['content'].strip().upper()
    except:
        return "THREAT"

def start_sentinel():
    print(Fore.CYAN + Style.BRIGHT + "[*] AI SENTINEL ACTIVE - MONITORING SECURITY LOGS")
    print("-" * 65)
    
    process = subprocess.Popen(
        ['docker', 'logs', '-f', CONTAINER_NAME],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )

    for line in iter(process.stdout.readline, ''):
        if "Failed password" in line:

            ip_match = re.search(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', line)
            if ip_match:
                ip = ip_match.group(0)
                
                print(Fore.YELLOW + f"[?] AI is analyzing attempt from: {ip}...")
                decision = analyze_with_ai(line)
                
                if "THREAT" in decision:
                    failed_attempts[ip] = failed_attempts.get(ip, 0) + 1
                    count = failed_attempts[ip]
                    
                    print(Fore.RED + f"[!] ALERT: AI confirmed threat! ({count}/{MAX_RETRIES})")
                    
                    if count >= MAX_RETRIES:
                        block_ip(ip)
                        failed_attempts[ip] = 0 
        
        elif line.strip():

            print(Fore.WHITE + Style.DIM + f"[-] Activity: {line.strip()[:60]}...")

if __name__ == "__main__":
    try:
        start_sentinel()
    except KeyboardInterrupt:
        print(Fore.MAGENTA + "\n[!] Sentinel stopped by user.")
