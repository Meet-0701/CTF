import os
import sqlite3
import zipfile
import io
from PIL import Image
import piexif
from scapy.all import Ether, IP, TCP, Raw, wrpcap

def generate_exif_image():
    print("[*] Generating EXIF image...")
    img = Image.new('RGB', (300, 300), color = (0, 255, 178))
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='JPEG')
    img_bytes = img_byte_arr.getvalue()
    
    exif_dict = {"0th": {}, "Exif": {}, "GPS": {}, "Interop": {}, "1st": {}, "thumbnail": None}
    exif_dict["0th"][piexif.ImageIFD.ImageDescription] = b"flag{metadata_tells_the_truth}"
    exif_dict["Exif"][piexif.ExifIFD.UserComment] = b"flag{metadata_tells_the_truth}"
    
    exif_bytes = piexif.dump(exif_dict)
    output_path = os.path.join("static", "challenge_assets", "evidence.jpg")
    piexif.insert(exif_bytes, img_bytes, output_path)
    print(f"[+] EXIF image generated at {output_path}")

def generate_stego_image():
    print("[*] Generating Stego image...")
    img = Image.new('RGB', (400, 400), color = (10, 15, 28))
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='JPEG')
    jpeg_bytes = img_byte_arr.getvalue()
    
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        zip_file.writestr("flag.txt", "flag{st3g0_zip_inside_image}")
    zip_bytes = zip_buffer.getvalue()
    
    combined_bytes = jpeg_bytes + zip_bytes
    output_path = os.path.join("static", "challenge_assets", "combined.jpg")
    with open(output_path, "wb") as f:
        f.write(combined_bytes)
    print(f"[+] Stego image generated at {output_path}")

def generate_pcap():
    print("[*] Generating PCAP file...")
    pkt1 = Ether()/IP(src="192.168.1.50", dst="10.0.0.5")/TCP(sport=51234, dport=80, seq=1000, ack=1, flags="PA")/Raw(load="GET /admin/api/secrets HTTP/1.1\r\nHost: internal-portal.techcore\r\nUser-Agent: Mozilla/5.0\r\n\r\n")
    pkt2 = Ether()/IP(src="10.0.0.5", dst="192.168.1.50")/TCP(sport=80, dport=51234, seq=1, ack=1092, flags="PA")/Raw(load="HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: 29\r\nServer: Custom-Core\r\n\r\nflag{w1resh4rk_http_stream}\r\n")
    
    output_path = os.path.join("static", "challenge_assets", "capture.pcap")
    wrpcap(output_path, [pkt1, pkt2])
    print(f"[+] PCAP file generated at {output_path}")

def generate_binary():
    print("[*] Generating simulated binary...")
    binary_data = b"MZ\x90\x00\x03\x00\x00\x00\x04\x00\x00\x00\xff\xff\x00\x00\xb8\x00\x00\x00\x00\x00\x00\x00@\x00\x00\x00\x00\x00\x00\x00"
    binary_data += b"This program cannot be run in DOS mode.\r\r\n$"
    binary_data += b"\x00" * 128
    binary_data += b"UPX0\x00\x00\x00\x00"
    binary_data += b"\x00" * 64
    binary_data += b"CRACKME_BYPASS_TOKEN_VAL_4591\x00"
    binary_data += b"Checking license...\x00"
    binary_data += b"License invalid!\x00"
    binary_data += b"flag{strings_reveal_secrets}\x00"
    binary_data += b"Error code: 0x80070005\x00"
import os
import sqlite3
import zipfile
import io
from PIL import Image
import piexif
from scapy.all import Ether, IP, TCP, Raw, wrpcap

def generate_exif_image():
    print("[*] Generating EXIF image...")
    img = Image.new('RGB', (300, 300), color = (0, 255, 178))
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='JPEG')
    img_bytes = img_byte_arr.getvalue()
    
    exif_dict = {"0th": {}, "Exif": {}, "GPS": {}, "Interop": {}, "1st": {}, "thumbnail": None}
    exif_dict["0th"][piexif.ImageIFD.ImageDescription] = b"flag{metadata_tells_the_truth}"
    exif_dict["Exif"][piexif.ExifIFD.UserComment] = b"flag{metadata_tells_the_truth}"
    
    exif_bytes = piexif.dump(exif_dict)
    output_path = os.path.join("static", "challenge_assets", "evidence.jpg")
    piexif.insert(exif_bytes, img_bytes, output_path)
    print(f"[+] EXIF image generated at {output_path}")

def generate_stego_image():
    print("[*] Generating Stego image...")
    img = Image.new('RGB', (400, 400), color = (10, 15, 28))
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='JPEG')
    jpeg_bytes = img_byte_arr.getvalue()
    
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        zip_file.writestr("flag.txt", "flag{st3g0_zip_inside_image}")
    zip_bytes = zip_buffer.getvalue()
    
    combined_bytes = jpeg_bytes + zip_bytes
    output_path = os.path.join("static", "challenge_assets", "combined.jpg")
    with open(output_path, "wb") as f:
        f.write(combined_bytes)
    print(f"[+] Stego image generated at {output_path}")

def generate_pcap():
    print("[*] Generating PCAP file...")
    pkt1 = Ether()/IP(src="192.168.1.50", dst="10.0.0.5")/TCP(sport=51234, dport=80, seq=1000, ack=1, flags="PA")/Raw(load="GET /admin/api/secrets HTTP/1.1\r\nHost: internal-portal.techcore\r\nUser-Agent: Mozilla/5.0\r\n\r\n")
    pkt2 = Ether()/IP(src="10.0.0.5", dst="192.168.1.50")/TCP(sport=80, dport=51234, seq=1, ack=1092, flags="PA")/Raw(load="HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: 29\r\nServer: Custom-Core\r\n\r\nflag{w1resh4rk_http_stream}\r\n")
    
    output_path = os.path.join("static", "challenge_assets", "capture.pcap")
    wrpcap(output_path, [pkt1, pkt2])
    print(f"[+] PCAP file generated at {output_path}")

def generate_binary():
    print("[*] Generating simulated binary...")
    binary_data = b"MZ\x90\x00\x03\x00\x00\x00\x04\x00\x00\x00\xff\xff\x00\x00\xb8\x00\x00\x00\x00\x00\x00\x00@\x00\x00\x00\x00\x00\x00\x00"
    binary_data += b"This program cannot be run in DOS mode.\r\r\n$"
    binary_data += b"\x00" * 128
    binary_data += b"UPX0\x00\x00\x00\x00"
    binary_data += b"\x00" * 64
    binary_data += b"CRACKME_BYPASS_TOKEN_VAL_4591\x00"
    binary_data += b"Checking license...\x00"
    binary_data += b"License invalid!\x00"
    binary_data += b"flag{strings_reveal_secrets}\x00"
    binary_data += b"Error code: 0x80070005\x00"
    
    output_path = os.path.join("static", "challenge_assets", "crackme.exe")
    with open(output_path, "wb") as f:
        f.write(binary_data)
    print(f"[+] Simulated binary generated at {output_path}")

def generate_bat_file():
    print("[*] Generating suspicious script...")
    bat_content = """@echo off
set part1=flag{st4t
set part2=ic_4n
set part3=alysis
set part4=_wins}
echo Scanning system files...
ping 127.0.0.1 -n 2 > nul
echo Scan complete.
:: build: %part1%%part2%%part3%%part4%
"""
    output_path = os.path.join("static", "challenge_assets", "suspicious.bat")
    with open(output_path, "w", newline="\r\n") as f:
        f.write(bat_content)
    print(f"[+] Suspicious script generated at {output_path}")

def init_sqlite_db():
    print("[*] Initializing SQLite database...")
    db_path = "challenge_data.db"
    
    if os.path.exists(db_path):
        os.remove(db_path)
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            password TEXT NOT NULL
        )
    """)
    cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", ("admin", "S3cur3P@ss!"))
    cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", ("guest", "guest123"))
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            secret_notes TEXT
        )
    """)
    
    cursor.execute("INSERT INTO products (name, price, secret_notes) VALUES (?, ?, ?)", ("Baseboard Firewall v1.2", 499.99, "Standard core layout."))
    cursor.execute("INSERT INTO products (name, price, secret_notes) VALUES (?, ?, ?)", ("Encrypted Memory Unit", 89.50, "Used for secure keys store."))
    cursor.execute("INSERT INTO products (name, price, secret_notes) VALUES (?, ?, ?)", ("TechCore SuperToken", 1250.00, "flag{union_select_all_the_things}"))
    cursor.execute("INSERT INTO products (name, price, secret_notes) VALUES (?, ?, ?)", ("Debug Access Cable", 15.00, "For serial console connections."))
    
    conn.commit()
    conn.close()
    print(f"[+] SQLite database generated at {db_path}")

if __name__ == "__main__":
    os.makedirs(os.path.join("static", "challenge_assets"), exist_ok=True)
    generate_exif_image()
    generate_stego_image()
    generate_pcap()
    generate_binary()
    generate_bat_file()
    init_sqlite_db()
    print("\n[SUCCESS] All challenge assets generated successfully!")
