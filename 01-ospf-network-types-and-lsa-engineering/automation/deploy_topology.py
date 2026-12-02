import requests
import time
import sys

GNS3_URL = "http://127.0.0.1:3088/v2"

def get_templates():
    r = requests.get(f"{GNS3_URL}/templates")
    r.raise_for_status()
    return r.json()

def create_project(name):
    # Check if exists
    r = requests.get(f"{GNS3_URL}/projects")
    r.raise_for_status()
    for p in r.json():
        if p['name'] == name:
            print(f"Project {name} already exists. Deleting it to recreate.")
            requests.delete(f"{GNS3_URL}/projects/{p['project_id']}")
            break
            
    r = requests.post(f"{GNS3_URL}/projects", json={"name": name})
    r.raise_for_status()
    return r.json()['project_id']

def create_node(project_id, name, template_id, x, y):
    data = {"name": name, "x": x, "y": y}
    r = requests.post(f"{GNS3_URL}/projects/{project_id}/templates/{template_id}", json=data)
    if r.status_code == 404:
        # Fallback to passing template_id in node creation
        r = requests.post(f"{GNS3_URL}/projects/{project_id}/nodes", json={"name": name, "template_id": template_id, "x": x, "y": y})
    r.raise_for_status()
    return r.json()['node_id']

def create_link(project_id, node1_id, port1, node2_id, port2):
    # Need to map adapter and port. For IOU, Ethernet0/0 is adapter 0, port 0. Ethernet0/1 is adapter 0, port 1.
    def parse_port(port_str):
        # e.g. "0/1" -> adapter 0, port 1
        adapter, port = map(int, port_str.split('/'))
        return adapter, port

    a1, p1 = parse_port(port1)
    a2, p2 = parse_port(port2)

    data = {
        "nodes": [
            {"node_id": node1_id, "adapter_number": a1, "port_number": p1},
            {"node_id": node2_id, "adapter_number": a2, "port_number": p2}
        ]
    }
    r = requests.post(f"{GNS3_URL}/projects/{project_id}/links", json=data)
    r.raise_for_status()

def main():
    templates = get_templates()
    l3_template_id = None
    l2_template_id = None
    
    for t in templates:
        if t['name'] == 'L3 Router':
            l3_template_id = t['template_id']
        elif t['name'] == 'L2 Switch':
            l2_template_id = t['template_id']

    if not l3_template_id or not l2_template_id:
        print("Required templates not found!")
        sys.exit(1)

    print("Creating project...")
    project_id = create_project("HCIP_OSPF_Lab3")

    print("Creating nodes...")
    r1_id = create_node(project_id, "R1", l3_template_id, -200, 0)
    r2_id = create_node(project_id, "R2", l3_template_id, -100, 0)
    r3_id = create_node(project_id, "R3", l3_template_id, 0, 0)
    r4_id = create_node(project_id, "R4", l3_template_id, 100, 0)
    r5_id = create_node(project_id, "R5", l3_template_id, 200, 0)
    s5_id = create_node(project_id, "S5", l2_template_id, -50, -100)

    print("Creating links...")
    # Link R1 (e0/0) to S5 (e0/0)
    create_link(project_id, r1_id, "0/0", s5_id, "0/0")
    # Link R2 (e0/0) to S5 (e0/1)
    create_link(project_id, r2_id, "0/0", s5_id, "0/1")
    # Link R3 (e0/0) to S5 (e0/2)
    create_link(project_id, r3_id, "0/0", s5_id, "0/2")
    # Link R4 (e0/0) to S5 (e0/3)
    create_link(project_id, r4_id, "0/0", s5_id, "0/3")
    
    # R4 GE0/0/2 -> R5 GE0/0/3 (Using Ethernet0/1 to Ethernet0/2 respectively)
    create_link(project_id, r4_id, "0/1", r5_id, "0/2")

    print("Starting nodes...")
    requests.post(f"{GNS3_URL}/projects/{project_id}/nodes/start")
    
    print("Done. Please wait for nodes to boot.")

if __name__ == "__main__":
    main()
