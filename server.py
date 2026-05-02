import socket
import threading

HOST = '127.0.0.1'
PORT = 5000  

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()

clients = []


print("Server running...")

while True:
    client, addr = server.accept()
    clients.append(client)
    