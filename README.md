# Enterprise Interior Gateway & Route-Control Architecture (OSPF, IS-IS & Mutual Redistribution)

![Architecture](https://img.shields.io/badge/Architecture-Hierarchical%20Link--State%20IGP%20%2B%20Route%20Control-0284c7?style=flat-square)
![OSPF](https://img.shields.io/badge/OSPFv2-LSA%20Engineering%20%7C%20Stub%20%7C%20Totally%20Stub%20%7C%20NSSA-0ea5e9?style=flat-square)
![IS-IS](https://img.shields.io/badge/IS--IS-Multi--Level%20L1%20%7C%20L1--2%20%7C%20L2%20Backbone-6366f1?style=flat-square)
![Policy](https://img.shields.io/badge/Loop%20Prevention-Dual--ASBR%20Tag%20%26%20AD%20Engineering-22c55e?style=flat-square)
![Multi-Vendor](https://img.shields.io/badge/Multi--Vendor-Cisco%20IOS%20%7C%20Huawei%20VRP-f97316?style=flat-square)

---

## 1. Executive Business Case & Architectural Overview

During corporate mergers, acquisitions, and multi-region WAN expansions, network architects must scale link-state Interior Gateway Protocols (**OSPF** and **IS-IS**) to thousands of prefixes without overwhelming branch router memory, and safely interconnect disparate routing domains across **dual redundant ASBRs** without triggering **Administrative Distance (`AD` / Preference) feedback routing loops** or suboptimal paths.

This repository delivers a four-module **Enterprise IGP & Route-Control Architecture**:

1. **[`01-ospf-network-types-and-lsa-engineering`](01-ospf-network-types-and-lsa-engineering/) — Multi-Area OSPFv2 Adjacencies, DR/BDR Election & LSA Types 1–5:**
   - Engineers deterministic `DR/BDR` election on Broadcast segments vs. Point-to-Point fast adjacency formation, analyzing how Type-1 (`Router`), Type-2 (`Network`), Type-3 (`Summary`), Type-4 (`ASBR Summary`), and Type-5 (`External`) LSAs construct the hierarchical SPF tree.
2. **[`02-ospf-stub-totally-stub-and-nssa`](02-ospf-stub-totally-stub-and-nssa/) — OSPF Special Area LSDB Optimization (`Stub`, `Totally Stubby` & `NSSA`):**
   - Compresses branch LSDBs by suppressing Type-4/5 External LSAs (and Type-3 Inter-Area LSAs in Totally Stubby / Totally NSSA areas), while allowing localized branch redistribution via **Type-7 → Type-5 NSSA ABR translation**.
3. **[`03-multi-level-isis-backbone`](03-multi-level-isis-backbone/) — Carrier & Enterprise Multi-Level IS-IS (`Level-1`, `Level-1-2`, `Level-2`):**
   - Implements CLNS/NSAP NET addressing (`49.xxxx`), DIS election, wide metrics, L1 `ATT`-bit default routing, and L2→L1 route leaking to eliminate suboptimal asymmetric exit selection.
4. **[`04-mutual-redistribution-and-loop-prevention`](04-mutual-redistribution-and-loop-prevention/) — Dual-ASBR Mutual Redistribution & Tag-Based Loop Prevention:**
   - Solves the classic **two-point OSPF ↔ IS-IS / External mutual redistribution loop** using deterministic **Route Tagging (`set tag` / `deny tag`)**, Prefix-Lists, and Administrative Distance (`distance` / `preference`) protection.

---

## 2. Production GNS3 Topologies Across All Four Modules

### Module 1: Multi-Area OSPF Adjacencies, DR/BDR & LSA Type 1–5 Engineering
![OSPF Adjacencies & LSAs Topology](01-ospf-network-types-and-lsa-engineering/docs/topology.png)

### Module 2: OSPF Stub, Totally Stubby & NSSA Area Optimization
![OSPF Stub & NSSA Topology](02-ospf-stub-totally-stub-and-nssa/docs/topology.png)

### Module 3: Multi-Level IS-IS (`L1`, `L1-2`, `L2`) Routing Architecture
![Multi-Level IS-IS Topology](03-multi-level-isis-backbone/docs/topology.png)

### Module 4: Dual-ASBR Mutual Redistribution & Route-Tag Loop Prevention
![Dual-ASBR Route Policy & Loop Prevention Topology](04-mutual-redistribution-and-loop-prevention/docs/topology.png)

---

## 3. Dual-ASBR Redistribution Loop Hazard & Tag Mitigation

```mermaid
flowchart LR
    subgraph DomainA["OSPF Domain (Internal AD 110 / Ext AD 110-150)"]
        R1["R1 (Originates Prefix X)"]
    end

    subgraph ASBRs["Redundant Boundary ASBRs"]
        R2["ASBR 1 (R2)<br/>Tags OSPF->ISIS: Tag 100<br/>Blocks ISIS->OSPF: Deny Tag 100"]
        R3["ASBR 2 (R3)<br/>Tags OSPF->ISIS: Tag 100<br/>Blocks ISIS->OSPF: Deny Tag 100"]
    end

    subgraph DomainB["IS-IS / Secondary Domain"]
        R4["R4 (Transit Core)"]
    end

    R1 -->|"OSPF LSA"| R2
    R1 -->|"OSPF LSA"| R3
    R2 -->|"Redistribute + Set Tag 100"| R4
    R4 -.->|"Advertises Back w/ Tag 100 — BLOCKED by Route-Map!"| R3
```

---

## 4. Multi-Vendor Implementation Reference (Cisco IOS ↔ Huawei VRP)

| IGP / Policy Capability | Cisco IOS (`15.x`) | Huawei VRP (`AR-Series`) |
| :--- | :--- | :--- |
| **OSPF Totally Stubby Area** | `area 1 stub no-summary` *(on ABR)* | `area 0.0.0.1` → `stub no-summary` |
| **OSPF Totally NSSA** | `area 2 nssa no-summary` *(on ABR)* | `area 0.0.0.2` → `nssa no-summary` |
| **IS-IS L2→L1 Route Leaking** | `distribute-list ... route-map ...` / `redistribute isis ip level-2 into level-1` | `isis 1` → `import-route isis level-2 into level-1 filter-policy ...` |
| **Tag-Based Loop Prevention** | `route-map OSPF_TO_ISIS deny 10` → `match tag 200`<br>`route-map OSPF_TO_ISIS permit 20` → `set tag 100` | `route-policy OSPF_TO_ISIS deny node 10` → `if-match tag 200`<br>`route-policy OSPF_TO_ISIS permit node 20` → `apply tag 100` |

---

## 5. Repository Structure

```text
enterprise-igp-ospf-isis-routing-policy/
├── README.md
├── 01-ospf-network-types-and-lsa-engineering/
│   ├── DESIGN_SPEC.md | docs/topology.png | topology/ | configs/ | automation/
├── 02-ospf-stub-totally-stub-and-nssa/
│   ├── DESIGN_SPEC.md | docs/topology.png | topology/ | configs/ | automation/
├── 03-multi-level-isis-backbone/
│   ├── DESIGN_SPEC.md | docs/topology.png | topology/ | configs/ | automation/
└── 04-mutual-redistribution-and-loop-prevention/
    ├── DESIGN_SPEC.md | docs/topology.png | topology/ | configs/ | automation/
```
