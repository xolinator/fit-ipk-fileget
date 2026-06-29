"""
############################################################################################################################

  Pocitacove komunikace a site - IPK
  Projekt c. 1

  Autor: Oliver Golec, xgolec00@stud.fit.vutbr.cz
  Datum: 29. 3. 2021
  Nazov suboru: fileget.py

  Popis: Klient pre distribuovany suborovy system.

##############################################################################################################################
"""
#!/usr/bin/env python3

import sys
import socket
import re

def check_args():

    if len(sys.argv) != 5:
        sys.exit('Incorrect number of arguments\n')
    
    try:
        nameserver = sys.argv[sys.argv.index('-n') + 1]
        surl = sys.argv[sys.argv.index('-f') + 1]
        return nameserver, surl
    except:
        sys.exit('Invalid arguments\n')

# Server name and IP adress syntax check
def get_names(nameserver, surl):

    if re.match(r"^[0-9\.]+[0-9]+:[0-9]+$", nameserver) and re.match(r"^fsp:\/\/.*\/.*", surl):

        # Extracting important names from arguments 
        server_nameserver, server_port = nameserver.split(':', 2)
        server_name, server_file = surl[6:].split("/", 1)

        return server_nameserver, server_port, server_name, server_file
    
    else:
        sys.exit("ERROR: NAMESERVER or SURL are not valid\n")

def name_service_protocol(server_name, server_port, surl):

    try:
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        message = "WHEREIS " + surl
        client_socket.sendto(("WHEREIS " + surl).encode(), (server_name, int(server_port)))

        # Exit if the message is not received within 10 seconds
        client_socket.settimeout(10.0)
        message = client_socket.recv(1024).decode()

    except:
        sys.exit("ERROR: Failed to create a socket or establish UDP connection\n")
    
    if not re.match(r"^\s*OK.*", message):
        sys.exit("ERROR: Name Service Protocol not able to translate the given server name\n")

    client_socket.close()
    return message

def fsp_protocol(server_name_ip, server_name, server_port, server_file):

    try:
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        client_socket.connect((server_name_ip, int(server_port)))
        message = ("GET " + server_file + " FSP/1.0\r\nAgent: xgolec00\r\nHostname: " + server_name + "\r\n\r\n").encode()

        # Exit if the message is not received within 10 seconds
        client_socket.settimeout(30.0)
        client_socket.send(message)
        server_message = client_socket.recv(1024).decode()
    except:
        sys.exit("ERROR: Failed to create a socket or establish TCP connection\n")

    if not re.match(r"^\s*FSP/1.0\s+Success.*", server_message):
        server_message = server_message.split("\r\n", 3)[3]
        sys.exit("ERROR: {}".format(server_message))

    server_message = server_message.split("\r\n", 3)[3]

    # Pripad, kedy sa subor nachadza v podadresari
    if re.match(r".*/.*", server_file):
            server_file = server_file.split("/")
            server_file = server_file[len(server_file) - 1]

    try:
        fp = open(server_file,"wb")
        fp.write(server_message.encode())
    except IOError:
        sys.exit('ERROR: Failed to open or create file {}'.format(server_file))

    buffer = b''
    while True:
        server_message = client_socket.recv(1024)
        if not server_message:
            break
        buffer += server_message

    fp.write(buffer)
    fp.close()
    client_socket.close()

nameserver, surl = check_args()
server_nameserver, server_port, server_name, server_file = get_names(nameserver, surl)
server_name_ip, server_port = name_service_protocol(server_nameserver, server_port, server_name)[3:].split(':', 2)

all_files = True if server_file == '*' else False

if all_files:
    fsp_protocol(server_name_ip, server_name, server_port, 'index')

    try:
        index_file = open("index", "r")
    except IOError:
        sys.exit("ERROR: Failed accessing index file")

    for file in index_file.read().splitlines():
        fsp_protocol(server_name_ip, server_name, server_port, file)
else:
    fsp_protocol(server_name_ip, server_name, server_port, server_file)