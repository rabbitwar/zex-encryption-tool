from cryptography.fernet import Fernet, InvalidToken
from colorama import Fore, Style, init
import os
import time

init(autoreset=True)

CUSTOM_EXT = ".zex"

def banner():
    print(Fore.CYAN + Style.BRIGHT + """
 ███████╗███████╗██╗  ██╗
 ╚══███╔╝██╔════╝╚██╗██╔╝
   ███╔╝ █████╗   ╚███╔╝ 
  ███╔╝  ██╔══╝   ██╔██╗ 
 ███████╗███████╗██╔╝ ██╗
 ╚══════╝╚══════╝╚═╝  ╚═╝
    Secure Rabbit File & Folder Crypto Tool
    """)

def loading(msg):
    print(Fore.YELLOW + msg, end="")
    for _ in range(3):
        time.sleep(0.4)
        print(".", end="")
    print()

def get_choice():
    while True:
        print(Fore.GREEN + "[1] Encrypt File / Folder")
        print(Fore.GREEN + "[2] Decrypt File / Folder\n")
        choice = input(Fore.WHITE + "Select option (1/2): ").strip()
        if choice in ["1", "2"]:
            return choice
        print(Fore.RED + "[-] Invalid option. Try again.\n")

def get_path():
    while True:
        path = input(Fore.WHITE + "Enter file or folder path: ").strip()
        if os.path.exists(path):
            return path
        print(Fore.RED + "[-] Path not found. Try again.\n")

def ask_delete():
    while True:
        ans = input(Fore.YELLOW + "Delete original after process? (y/n): ").strip().lower()
        if ans in ["y", "n"]:
            return ans == "y"
        print(Fore.RED + "[-] Please enter y or n.\n")

# -------- FILE FUNCTIONS --------
def encrypt_file(path, cipher):
    with open(path, "rb") as f:
        data = f.read()
    encrypted = cipher.encrypt(data)

    new_path = path + CUSTOM_EXT
    with open(new_path, "wb") as f:
        f.write(encrypted)

def decrypt_file(path, cipher):
    with open(path, "rb") as f:
        data = f.read()
    decrypted = cipher.decrypt(data)

    if path.endswith(CUSTOM_EXT):
        new_path = path[:-len(CUSTOM_EXT)]
    else:
        new_path = "decrypted_" + path

    with open(new_path, "wb") as f:
        f.write(decrypted)

# -------- FOLDER FUNCTIONS --------
def process_folder(folder, mode, cipher, delete_original):
    for root, _, files in os.walk(folder):
        for file in files:
            full_path = os.path.join(root, file)
            try:
                if mode == "encrypt" and not file.endswith(CUSTOM_EXT):
                    encrypt_file(full_path, cipher)
                    if delete_original:
                        os.remove(full_path)

                elif mode == "decrypt" and file.endswith(CUSTOM_EXT):
                    decrypt_file(full_path, cipher)
                    if delete_original:
                        os.remove(full_path)

            except Exception as e:
                print(Fore.RED + f"[-] Error processing {full_path}: {e}")

def main():
    banner()
    choice = get_choice()
    path = get_path()

    try:
        # ---------------- ENCRYPT ----------------
        if choice == "1":
            loading("Encrypting")

            key = Fernet.generate_key()
            cipher = Fernet(key)

            delete_original = ask_delete()

            if os.path.isfile(path):
                encrypt_file(path, cipher)
                if delete_original:
                    os.remove(path)
            else:
                process_folder(path, "encrypt", cipher, delete_original)

            print(Fore.GREEN + "[+] Encryption successful")
            print(Fore.YELLOW + Style.BRIGHT + "\n[!] SAVE THIS KEY SAFELY:")
            print(Fore.WHITE + key.decode())

        # ---------------- DECRYPT ----------------
        else:
            while True:
                key = input(Fore.WHITE + "Enter decryption key: ").encode()
                try:
                    cipher = Fernet(key)
                    break
                except Exception:
                    print(Fore.RED + "[-] Invalid key format.\n")

            loading("Decrypting")
            delete_original = ask_delete()

            if os.path.isfile(path):
                decrypt_file(path, cipher)
                if delete_original:
                    os.remove(path)
            else:
                process_folder(path, "decrypt", cipher, delete_original)

            print(Fore.GREEN + "[+] Decryption successful")

    except InvalidToken:
        print(Fore.RED + "[-] Wrong key! Decryption failed")
    except Exception as e:
        print(Fore.RED + f"[-] Error: {e}")

if __name__ == "__main__":
    main()

