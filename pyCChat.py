#!/usr/bin/env python
from socket import *
import sys
import threading

class TCPClient:
    def __init__(self):
        pass

    def Create(self):
        if len(sys.argv) != 3:
            print('Penggunaan: python ' + sys.argv[0] + ' [ip_server] [port]')
            sys.exit(1)
        else:
            self.HOST = sys.argv[1]
            self.PORT = sys.argv[2]
            
        try:
            self.sockTCP = socket(AF_INET, SOCK_STREAM)
            self.sockTCP.connect((self.HOST, int(self.PORT)))
        except:
            print('Gagal terhubung ke server.')
            sys.exit()
        else:
            print(f'Berhasil Konek ke {self.HOST}')
            print('Menunggu identitas dari server...')
            print('-------------------------------------------')

    def send_message(self):
        while True:
            try:
                pesan = input() 
                
                if pesan:
                    self.sockTCP.send(pesan.encode())
            except:
                print("Error pengiriman.")
                break

    def receive_message(self):
        while True:
            try:
                data = self.sockTCP.recv(1024).decode()
                if not data: break
                
                print(data) 
            except:
                print("Koneksi terputus.")
                self.sockTCP.close()
                sys.exit()

    def Run(self):
        self.Create()
        
        thread_recv = threading.Thread(target=self.receive_message)
        thread_recv.daemon = True
        thread_recv.start()
        
        self.send_message()

if __name__ == '__main__':
    try:
        TCPClient().Run()
    except KeyboardInterrupt:
        print("\nKeluar chat.")