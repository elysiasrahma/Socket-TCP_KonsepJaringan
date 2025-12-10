#!/usr/bin/env python
from socket import *
import sys
import threading
from datetime import datetime

class Warna:
    # --- PALET WARNA ---
    BIRU_MUDA = "\033[96m"
    HIJAU     = "\033[92m"
    UNGU      = "\033[95m"  # Magenta/Pink
    
    # Warna Khusus Admin & Sistem
    COKLAT    = "\033[33m"  
    ABU       = "\033[90m"
    RESET     = "\033[0m"
    BOLD      = "\033[1m"
    
    # List 3 Warna yang akan diputar-putar
    DAFTAR_CLIENT = [BIRU_MUDA, HIJAU, UNGU]

class TCPServer:
    def __init__(self):
        self.clients = []
        self.client_colors = {} # library warna
        self.client_count = 0

        if len(sys.argv) != 3:
            print(f"{Warna.COKLAT}Penggunaan: python {sys.argv[0]} [ip_address] [nomor_port]{Warna.RESET}")
            sys.exit(1)
        else:
            self.HOST = sys.argv[1]
            self.PORT = int(sys.argv[2])

    def Create(self):
        try:
            self.sockTCP = socket(AF_INET, SOCK_STREAM)
            self.sockTCP.bind((self.HOST, self.PORT))
            self.sockTCP.listen(5)
        except Exception as e:
            print(f"{Warna.COKLAT}Socket error: {e}{Warna.RESET}")
            sys.exit()
        else:
            print(f"{Warna.COKLAT}SERVER AKTIF DI {self.HOST}:{self.PORT}{Warna.RESET}")
            print("-----------------------------------------")

    def broadcast(self, message):
        for client in self.clients:
            try:
                client.send(message.encode())
            except:
                client.close()
                if client in self.clients:
                    self.clients.remove(client)
                # Hapus data warna jika client putus (bersih-bersih)
                if client in self.client_colors:
                    del self.client_colors[client]

    def handle_client(self, koneksi, alamat, client_name):
        # Ambil warna yang sudah ditentukan untuk user ini
        warna_user = self.client_colors[koneksi]
        
        while True:
            try:
                data = koneksi.recv(1024).decode()
                if not data: break
                
                waktu = datetime.now().strftime("%d/%m/%Y %H:%M")
                
                # --- FORMAT PESAN DINAMIS ---
                # Menggunakan variabel 'warna_user' yang beda-beda tiap orang
                pesan_lengkap = (
                    f"{Warna.ABU}[{waktu}]{Warna.RESET} "
                    f"{warna_user}{Warna.BOLD}{client_name}{Warna.RESET}: "
                    f"{warna_user}{data}{Warna.RESET}"
                )
                
                print(pesan_lengkap)
                self.broadcast(pesan_lengkap)
                
            except:
                break
        
        print(f"--- {client_name} keluar ---")
        if koneksi in self.clients:
            self.clients.remove(koneksi)
        if koneksi in self.client_colors:
            del self.client_colors[koneksi]
        koneksi.close()

    def server_input(self):
        while True:
            pesan = input()
            if pesan:
                waktu = datetime.now().strftime("%d/%m/%Y %H:%M")
                # Admin tetap setia dengan warna Coklat/Kuning
                pesan_admin = (
                    f"{Warna.ABU}[{waktu}]{Warna.RESET} "
                    f"{Warna.COKLAT}{Warna.BOLD}ADMIN (Server):{Warna.RESET} "
                    f"{Warna.COKLAT}{pesan}{Warna.RESET}"
                )
                print(pesan_admin) 
                self.broadcast(pesan_admin)

    def Accept(self):
        thread_admin = threading.Thread(target=self.server_input)
        thread_admin.daemon = True
        thread_admin.start()

        while True:
            koneksi, alamat = self.sockTCP.accept()
            
            self.client_count += 1
            nama_client = f"Client {self.client_count}"
            self.clients.append(koneksi)
            
            # --- LOGIKA ROTASI WARNA ---
            # index 0, 1, 2, 0, 1, 2 ...
            index_warna = (self.client_count - 1) % len(Warna.DAFTAR_CLIENT)
            warna_terpilih = Warna.DAFTAR_CLIENT[index_warna]
            
            # Simpan warna pilihan ke kamus (dictionary)
            self.client_colors[koneksi] = warna_terpilih
            
            print(f"+++ Masuk: {alamat} sebagai {nama_client} (Warna Index: {index_warna}) +++")
            
            # Kirim salam dengan warna user tersebut
            salam = f"{warna_terpilih}INFO SISTEM: Anda terhubung sebagai {nama_client}{Warna.RESET}"
            koneksi.send(salam.encode())
            
            thread_client = threading.Thread(target=self.handle_client, args=(koneksi, alamat, nama_client))
            thread_client.daemon = True
            thread_client.start()

    def Run(self):
        self.Create()
        self.Accept()
    
    def __del__(self):
        self.sockTCP.close()

if __name__ == '__main__':
    try:
        TCPServer().Run()
    except KeyboardInterrupt: 
        print(f"\nServer dimatikan.")