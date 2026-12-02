import requests
import time
import sys

GNS3_URL = "http://127.0.0.1:3088/v2"

def get_templates():
    r = requests.get(f"{GNS3_URL}/templates")
    r.raise_for_status()
    return r.json()

def create_project(name):
    r = requests.get(f"{GNS3_URL}/projects")
    r.raise_for_status()
    for p in r.json():
        if p['name'] == name:
            requests.delete(f"{GNS3_URL}/projects/{p['project_id']}")
            break
    r = requests.post(f"{GNS3_URL}/projects", json={"name": name})
    r.raise_for_status()
    return r.json()['project_id']

def create_node(project_id, name, template_id, x, y):
    data = {"name": name, "x": x, "y": y}
    r = requests.post(f"{GNS3_URL}/projects/{project_id}/templates/{template_id}", json=data)
    if r.status_code == 404:
        r = requests.post(f"{GNS3_URL}/projects/{project_id}/nodes", json={"name": name, "template_id": template_id, "x": x, "y": y})
    r.raise_for_status()
    return r.json()['node_id']

def create_link(project_id, node1_id, port1, node2_id, port2):
    def parse_port(port_str):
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
    requests.post(f"{GNS3_URL}/projects/{project_id}/links", json=data).raise_for_status()

def main():
    templates = get_templates()
    l3_template_id = next((t['template_id'] for t in templates if t['name'] == 'L3 Router'), None)
    
    if not l3_template_id:
        sys.exit(1)

    project_id = create_project("HCIP_RoutingPolicy_Lab1")

    r1_id = create_node(project_id, "R1", l3_template_id, -100, -100)
    r2_id = create_node(project_id, "R2", l3_template_id, 100, -100)
    r3_id = create_node(project_id, "R3", l3_template_id, -100, 100)
    r4_id = create_node(project_id, "R4", l3_template_id, 100, 100)

    # Links
    create_link(project_id, r1_id, "0/0", r2_id, "0/0") # R1 e0/0 <-> R2 e0/0 (10.0.12.x) - ISIS
    create_link(project_id, r1_id, "0/1", r3_id, "0/0") # R1 e0/1 <-> R3 e0/0 (10.0.13.x) - OSPF
    create_link(project_id, r2_id, "0/1", r4_id, "0/0") # R2 e0/1 <-> R4 e0/0 (10.0.24.x) - BGP
    create_link(project_id, r3_id, "0/1", r4_id, "0/1") # R3 e0/1 <-> R4 e0/1 (10.0.34.x) - OSPF

    requests.post(f"{GNS3_URL}/projects/{project_id}/nodes/start")

if __name__ == "__main__":
    main()
