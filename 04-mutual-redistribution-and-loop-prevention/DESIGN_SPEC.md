# LAB 1: Route Import and Control (Cisco IOS Version)

## Objectives
Upon completion of this task, you will be able to:
- Use Route-Policy to filter routes when importing routes.
- Use Route-Policy to modify route attributes (tags) when importing routes.
- Use a filter-policy (distribute-list) to filter routes from being added to the routing table.

## Networking Topology
The topology consists of 4 routers:
- **R1, R2, R3** run OSPF (Area 0).
- **R3, R4** run IS-IS (Area 49.0001, Level-1).
- **R1** has three loopback interfaces simulating services A, B, and C.

### IP Address Plan
- **R1**: Ethernet0/0 (`10.0.12.1/24`), Loopback0 (`10.0.1.1/32`), Loopback1 (Service A: `172.16.1.1/24`), Loopback2 (Service B: `172.16.2.1/24`), Loopback3 (Service C: `172.16.3.1/24`)
- **R2**: Ethernet0/0 (`10.0.12.2/24`), Ethernet0/1 (`10.0.23.2/24`), Loopback0 (`10.0.2.2/32`)
- **R3**: Ethernet0/0 (`10.0.23.3/24`), Ethernet0/1 (`10.0.34.3/24`), Loopback0 (`10.0.3.3/32`)
- **R4**: Ethernet0/0 (`10.0.34.4/24`), Loopback0 (`10.0.4.4/32`)

## Configuration Procedure

### Step 1: Base Configuration
Configure the IP addresses on all routers as per the topology.
Enable OSPF Area 0 on the interconnecting links between R1, R2, R3 and their Loopback0 interfaces.
Enable IS-IS Level-1 on the link between R3, R4 and R4's Loopback0.

### Step 2: Import Direct Routes on R1 with Route-Map
We want to import direct routes into OSPF on R1, but apply a routing policy. 
- Allow `172.16.1.0/24` (Service A) and set tag 10.
- Allow `172.16.2.0/24` (Service B) and set tag 20.
- Deny `172.16.3.0/24` (Service C).

```ios
! On R1
ip prefix-list 1 permit 172.16.1.0/24
ip prefix-list 2 permit 172.16.2.0/24

route-map hcip permit 10
 match ip address prefix-list 1
 set tag 10
route-map hcip permit 20
 match ip address prefix-list 2
 set tag 20

router ospf 1
 router-id 10.0.1.1
 redistribute connected subnets route-map hcip
```
*Note: Because there is no default permit in the route-map, the `172.16.3.0/24` route is implicitly denied.*

### Step 3: Configure Filter-Policy (distribute-list) on R2
R2 does not need the route to Service A (`172.16.1.0/24`). We apply an inbound distribute-list to prevent it from entering the routing table.

```ios
! On R2
access-list 10 deny 172.16.1.0 0.0.0.255
access-list 10 permit any

router ospf 1
 distribute-list 10 in
```
*Note: This filters the route from the routing table, but it remains in the OSPF LSDB.*

### Step 4: Import OSPF into IS-IS on R3
R3 imports OSPF routes into IS-IS, but should only import the route to Service A. We can use the tag 10 set by R1.

```ios
! On R3
route-map hcip permit 10
 match tag 10

router isis 1
 redistribute ospf 1 level-1 route-map hcip
```

### Step 5: Verification
- **On R1**: Verify that OSPF LSDB contains Type-5 AS External LSAs for `172.16.1.0/24` (Tag 10) and `172.16.2.0/24` (Tag 20).
- **On R2**: Check `show ip route ospf`. You should see `172.16.2.0/24`, but NOT `172.16.1.0/24` (filtered by distribute-list).
- **On R4**: Check `show isis route`. You should see `172.16.1.0/24` imported from OSPF, but not `172.16.2.0/24` because R3 filtered it based on the tag.
