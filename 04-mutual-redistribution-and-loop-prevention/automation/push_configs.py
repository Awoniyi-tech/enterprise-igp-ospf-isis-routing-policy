import telnetlib
import time
import requests
import sys

GNS3_URL = "http://127.0.0.1:3088/v2"
PROJECT_NAME = "HCIP_RoutingPolicy_Lab1"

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
        "interface Loopback0",
        "ip address 10.0.1.1 255.255.255.255",
        "exit",
        "interface Loopback1",
        "ip address 172.16.1.1 255.255.255.0",
        "exit",
        "interface Loopback2",
        "ip address 172.16.2.1 255.255.255.0",
        "exit",
        "interface Loopback3",
        "ip address 172.16.3.1 255.255.255.0",
        "exit",
        "interface Ethernet0/0",
        "ip address 10.0.12.1 255.255.255.0",
        "no shutdown",
        "exit",
        "ip prefix-list 1 permit 172.16.1.0/24",
        "ip prefix-list 2 permit 172.16.2.0/24",
        "route-map hcip permit 10",
        "match ip address prefix-list 1",
        "set tag 10",
        "exit",
        "route-map hcip permit 20",
        "match ip address prefix-list 2",
        "set tag 20",
        "exit",
        "router ospf 1",
        "router-id 10.0.1.1",
        "network 10.0.1.1 0.0.0.0 area 0",
        "network 10.0.12.1 0.0.0.0 area 0",
        "redistribute connected subnets route-map hcip",
        "exit"
    ],
    "R2": [
        "hostname R2",
        "interface Loopback0",
        "ip address 10.0.2.2 255.255.255.255",
        "exit",
        "interface Ethernet0/0",
        "ip address 10.0.12.2 255.255.255.0",
        "no shutdown",
        "exit",
        "interface Ethernet0/1",
        "ip address 10.0.23.2 255.255.255.0",
        "no shutdown",
        "exit",
        "access-list 10 deny 172.16.1.0 0.0.0.255",
        "access-list 10 permit any",
        "router ospf 1",
        "router-id 10.0.2.2",
        "network 10.0.2.2 0.0.0.0 area 0",
        "network 10.0.12.2 0.0.0.0 area 0",
        "network 10.0.23.2 0.0.0.0 area 0",
        "distribute-list 10 in",
        "exit"
    ],
    "R3": [
        "hostname R3",
        "interface Loopback0",
        "ip address 10.0.3.3 255.255.255.255",
        "exit",
        "interface Ethernet0/0",
        "ip address 10.0.23.3 255.255.255.0",
        "no shutdown",
        "exit",
        "interface Ethernet0/1",
        "ip address 10.0.34.3 255.255.255.0",
        "ip router isis 1",
        "no shutdown",
        "exit",
        "router ospf 1",
        "router-id 10.0.3.3",
        "network 10.0.3.3 0.0.0.0 area 0",
        "network 10.0.23.3 0.0.0.0 area 0",
        "exit",
        "router isis 1",
        "net 49.0001.0000.0000.0003.00",
        "is-type level-1",
        "exit",
        "route-map hcip permit 10",
        "match tag 10",
        "exit",
        "router isis 1",
        "redistribute ospf 1 level-1 route-map hcip",
        "exit"
    ],
    "R4": [
        "hostname R4",
        "interface Loopback0",
        "ip address 10.0.4.4 255.255.255.255",
        "ip router isis 1",
        "exit",
        "interface Ethernet0/0",
        "ip address 10.0.34.4 255.255.255.0",
        "ip router isis 1",
        "no shutdown",
        "exit",
        "router isis 1",
        "net 49.0001.0000.0000.0004.00",
        "is-type level-1",
        "exit"
    ]
}

def main():
    print("Waiting 60 seconds for nodes to finish booting...")
    time.sleep(60)
    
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
