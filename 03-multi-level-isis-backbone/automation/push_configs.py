import telnetlib
import time
import requests
import sys

GNS3_URL = "http://127.0.0.1:3088/v2"
PROJECT_NAME = "HCIP_ISIS_Lab1"

def get_project_id():
    r = requests.get(f"{GNS3_URL}/projects")
    r.raise_for_status()
    for p in r.json():
        if p['name'] == PROJECT_NAME:
            return p['project_id']
    return None

def get_nodes(project_id):
    r = requests.get(f"{GNS3_URL}/projects/{project_id}/nodes")
    r.raise_for_status()
    return r.json()

def configure_node(node_name, console_host, console_port, commands):
    print(f"Configuring {node_name} on {console_host}:{console_port}...")
    try:
        tn = telnetlib.Telnet(console_host, console_port, timeout=10)
        tn.write(b"\r\n")
        time.sleep(2)
        
        tn.write(b"enable\r\n")
        time.sleep(1)
        tn.write(b"configure terminal\r\n")
        time.sleep(1)
        
        for cmd in commands:
            tn.write(cmd.encode('ascii') + b"\r\n")
            time.sleep(0.5)
            
        tn.write(b"end\r\n")
        time.sleep(1)
        tn.write(b"write memory\r\n")
        time.sleep(2)
        
        tn.close()
        print(f"Finished configuring {node_name}.")
    except Exception as e:
        print(f"Failed to configure {node_name}: {e}")

configs = {
    "R1": [
        "hostname R1",
        "key chain auth",
        "key 1",
        "key-string huawei",
        "exit",
        "exit",
        "router isis 1",
        "is-type level-1",
        "net 49.0001.0000.0000.0001.00",
        "exit",
        "interface Loopback0",
        "ip address 10.0.1.1 255.255.255.255",
        "ip router isis 1",
        "exit",
        "interface Ethernet0/0",
        "ip address 10.0.123.1 255.255.255.0",
        "ip router isis 1",
        "isis authentication mode md5",
        "isis authentication key-chain auth",
        "isis priority 127",
        "no shutdown",
        "exit"
    ],
    "R2": [
        "hostname R2",
        "key chain auth",
        "key 1",
        "key-string huawei",
        "exit",
        "exit",
        "router isis 1",
        "net 49.0001.0000.0000.0002.00",
        "exit",
        "interface Loopback0",
        "ip address 10.0.2.2 255.255.255.255",
        "ip router isis 1",
        "exit",
        "interface Ethernet0/0",
        "ip address 10.0.123.2 255.255.255.0",
        "ip router isis 1",
        "isis authentication mode md5",
        "isis authentication key-chain auth",
        "no shutdown",
        "exit",
        "interface Ethernet0/1",
        "ip address 10.0.24.2 255.255.255.0",
        "ip router isis 1",
        "isis authentication mode md5",
        "isis authentication key-chain auth",
        "no shutdown",
        "exit"
    ],
    "R3": [
        "hostname R3",
        "key chain auth",
        "key 1",
        "key-string huawei",
        "exit",
        "exit",
        "access-list 10 permit any",
        "router isis 1",
        "net 49.0001.0000.0000.0003.00",
        "redistribute isis ip level-2 into level-1 distribute-list 10",
        "exit",
        "interface Loopback0",
        "ip address 10.0.3.3 255.255.255.255",
        "ip router isis 1",
        "exit",
        "interface Ethernet0/0",
        "ip address 10.0.123.3 255.255.255.0",
        "ip router isis 1",
        "isis authentication mode md5",
        "isis authentication key-chain auth",
        "no shutdown",
        "exit",
        "interface Ethernet0/1",
        "ip address 10.0.34.3 255.255.255.0",
        "ip router isis 1",
        "isis authentication mode md5",
        "isis authentication key-chain auth",
        "no shutdown",
        "exit"
    ],
    "R4": [
        "hostname R4",
        "key chain auth",
        "key 1",
        "key-string huawei",
        "exit",
        "exit",
        "router isis 1",
        "is-type level-2-only",
        "net 49.0002.0000.0000.0004.00",
        "exit",
        "interface Loopback0",
        "ip address 10.0.4.4 255.255.255.255",
        "ip router isis 1",
        "exit",
        "interface Ethernet0/0",
        "ip address 10.0.24.4 255.255.255.0",
        "ip router isis 1",
        "isis authentication mode md5",
        "isis authentication key-chain auth",
        "no shutdown",
        "exit",
        "interface Ethernet0/1",
        "ip address 10.0.34.4 255.255.255.0",
        "ip router isis 1",
        "isis authentication mode md5",
        "isis authentication key-chain auth",
        "isis metric 15",
        "no shutdown",
        "exit",
        "interface Ethernet0/2",
        "ip address 10.0.45.4 255.255.255.0",
        "ip router isis 1",
        "isis authentication mode md5",
        "isis authentication key-chain auth",
        "no shutdown",
        "exit"
    ],
    "R5": [
        "hostname R5",
        "key chain auth",
        "key 1",
        "key-string huawei",
        "exit",
        "exit",
        "router isis 1",
        "is-type level-2-only",
        "net 49.0002.0000.0000.0005.00",
        "redistribute connected",
        "exit",
        "interface Loopback0",
        "ip address 10.0.5.5 255.255.255.255",
        "ip router isis 1",
        "exit",
        "interface Loopback1",
        "ip address 192.168.1.1 255.255.255.255",
        "exit",
        "interface Ethernet0/0",
        "ip address 10.0.45.5 255.255.255.0",
        "ip router isis 1",
        "isis authentication mode md5",
        "isis authentication key-chain auth",
        "no shutdown",
        "exit"
    ]
}

def main():
    # print("Waiting 60 seconds for nodes to finish booting...")
    # time.sleep(60)
    
    project_id = get_project_id()
    if not project_id:
        print("Project not found.")
        sys.exit(1)
        
    nodes = get_nodes(project_id)
    for node in nodes:
        name = node['name']
        if name in configs:
            console = node.get('console')
            console_host = node.get('console_host', '127.0.0.1')
            if console:
                configure_node(name, console_host, console, configs[name])

if __name__ == "__main__":
    main()
