import requests
import time
import json
import urllib.parse
import sys

GNS3_URL = "http://127.0.0.1:3088/v2"
PROJECT_NAME = "HCIP_OSPF_Lab4_v3"
PROJECT_PATH = f"C:/Users/User/GNS3/projects/{PROJECT_NAME}"

def main():
    print(f"Creating project {PROJECT_NAME}...")
    
    # 1. Delete if exists
    r = requests.get(f"{GNS3_URL}/projects")
    for p in r.json():
        if p['name'] == PROJECT_NAME:
            requests.delete(f"{GNS3_URL}/projects/{p['project_id']}")
            break

    # 2. Create project with specific PATH
    data = {'name': PROJECT_NAME, 'path': PROJECT_PATH}
    r = requests.post(f"{GNS3_URL}/projects", json=data)
    if r.status_code != 201:
        print(f"Failed to create project: {r.text}")
        return
    project_id = r.json()['project_id']
    print(f"Project created with ID: {project_id}")

    # 3. Get Template ID for Cisco router (assuming Cisco IOSv or IOU)
    r = requests.get(f"{GNS3_URL}/templates")
    router_template_id = None
    for t in r.json():
        if t['name'] == 'L3 Router' or t['name'] == 'Cisco IOSv':
            router_template_id = t['template_id']
            print(f"Using router template: {t['name']}")
            break
    
    if not router_template_id:
        print("Could not find a router template!")
        return

    # 4. Create Nodes
    def create_node(name, x, y):
        data = {"name": name, "x": x, "y": y, "compute_id": "local"}
        r = requests.post(f"{GNS3_URL}/projects/{project_id}/templates/{router_template_id}", json=data)
        return r.json()['node_id']

    print("Creating routers...")
    r1_id = create_node("R1", -300, -100)
    r2_id = create_node("R2", -300, 100)
    r3_id = create_node("R3", 0, 0)
    r4_id = create_node("R4", 250, 0)
    r5_id = create_node("R5", 500, 0)

    # 5. Create Links
    def create_link(node1, port1, node2, port2):
        data = {
            "nodes": [
                {"node_id": node1, "adapter_number": 0, "port_number": port1},
                {"node_id": node2, "adapter_number": 0, "port_number": port2}
            ]
        }
        requests.post(f"{GNS3_URL}/projects/{project_id}/links", json=data)

    print("Creating links...")
    # R1 <-> R3
    create_link(r1_id, 0, r3_id, 0)
    # R2 <-> R3
    create_link(r2_id, 0, r3_id, 1)
    # R3 <-> R4
    create_link(r3_id, 2, r4_id, 0)
    # R4 <-> R5
    create_link(r4_id, 1, r5_id, 0)

    # 6. Add Visuals (Areas & IP Labels)
    def add_label(text, x, y, color="#000000"):
        svg = f'<svg><text font-family="sans-serif" font-size="12" fill="{color}">{text}</text></svg>'
        data = {"x": int(x), "y": int(y), "svg": svg}
        requests.post(f"{GNS3_URL}/projects/{project_id}/drawings", json=data)

    print("Adding labels...")
    add_label("Area 2 (Stub)", -200, -80, "#e95c50")
    add_label("Area 3", -200, 80, "#e95c50")
    add_label("Area 0", 100, -20, "#e95c50")
    add_label("Area 1 (NSSA)", 350, -20, "#e95c50")

    add_label("10.0.13.0/24", -150, -30)
    add_label("10.0.23.0/24", -150, 40)
    add_label("10.0.34.0/24", 100, 15)
    add_label("10.0.45.0/24", 350, 15)

    add_label("Loopback0: 10.0.1.1/32", -350, -140)
    add_label("Loopback0: 10.0.2.2/32", -350, 150)
    add_label("Loopback0: 10.0.3.3/32", 0, -40)
    add_label("Loopback0: 10.0.4.4/32", 250, -40)
    add_label("Loopback0: 10.0.5.5/32", 500, -40)

    print("Starting all nodes...")
    requests.post(f"{GNS3_URL}/projects/{project_id}/nodes/start")
    
    print("Topology setup complete!")

if __name__ == "__main__":
    main()
