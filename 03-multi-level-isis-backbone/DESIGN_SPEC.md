# LAB 1: IS-IS Configuration Experiment (Cisco IOS Version)

## Objectives
Upon completion of this task, you will be able to:
- Perform basic IS-IS configurations.
- Change the IS-IS DIS (Designated Intermediate System) priority.
- Change the IS-IS network type.
- Import external routes to IS-IS.
- Change the IS-IS interface cost.
- Configure IS-IS route leaking.

## Networking Topology
The topology consists of 5 routers connected in multiple IS-IS areas:
- **Area 49.0001 (Level-1)**: R1, R2, and R3.
- **Area 49.0002 (Level-2)**: R4 and R5.
- S1 is a switch connecting R1, R2, and R3.
- R2 and R3 are Level-1-2 routers connecting Area 49.0001 and Area 49.0002.

### IP Address Plan
- **R1**: Ethernet0/0 (`10.0.123.1/24`), Loopback0 (`10.0.1.1/32`)
- **R2**: Ethernet0/0 (`10.0.123.2/24`), Ethernet0/1 (`10.0.24.2/24`), Loopback0 (`10.0.2.2/32`)
- **R3**: Ethernet0/0 (`10.0.123.3/24`), Ethernet0/1 (`10.0.34.3/24`), Loopback0 (`10.0.3.3/32`)
- **R4**: Ethernet0/0 (`10.0.24.4/24`), Ethernet0/1 (`10.0.34.4/24`), Ethernet0/2 (`10.0.45.4/24`), Loopback0 (`10.0.4.4/32`)
- **R5**: Ethernet0/0 (`10.0.45.5/24`), Loopback0 (`10.0.5.5/32`), Loopback1 (`192.168.1.1/32`)

## Configuration Procedure

### Step 1: Basic IP Configuration
Configure the IP addresses on all routers as per the topology.
```ios
! Example for R1
interface Loopback0
 ip address 10.0.1.1 255.255.255.255
interface Ethernet0/0
 ip address 10.0.123.1 255.255.255.0
 no shut
```

### Step 2: Configure IS-IS and Areas
Enable IS-IS on the routers and configure their network entity titles (NETs). Enable IS-IS on the specific interfaces.

```ios
! R1 (Level-1 router in Area 49.0001)
router isis 1
 net 49.0001.0000.0000.0001.00
 is-type level-1
interface Loopback0
 ip router isis 1
interface Ethernet0/0
 ip router isis 1

! R2 (Level-1-2 router between Area 49.0001 and 49.0002)
router isis 1
 net 49.0001.0000.0000.0002.00
interface Loopback0
 ip router isis 1
interface Ethernet0/0
 ip router isis 1
interface Ethernet0/1
 ip router isis 1

! R3 (Level-1-2 router between Area 49.0001 and 49.0002)
router isis 1
 net 49.0001.0000.0000.0003.00
interface Loopback0
 ip router isis 1
interface Ethernet0/0
 ip router isis 1
interface Ethernet0/1
 ip router isis 1

! R4 (Level-2 router in Area 49.0002)
router isis 1
 net 49.0002.0000.0000.0004.00
 is-type level-2-only
interface Loopback0
 ip router isis 1
interface Ethernet0/0
 ip router isis 1
interface Ethernet0/1
 ip router isis 1
interface Ethernet0/2
 ip router isis 1

! R5 (Level-2 router in Area 49.0002)
router isis 1
 net 49.0002.0000.0000.0005.00
 is-type level-2-only
 redistribute connected
interface Loopback0
 ip router isis 1
interface Ethernet0/0
 ip router isis 1
```

### Step 3: DIS Election and Priority
R1's priority is set to 127 so that it becomes the DIS on the `10.0.123.0/24` network segment.
```ios
! On R1
interface Ethernet0/0
 isis priority 127
```

### Step 4: Metric Changes and Route Leaking
To balance the traffic or direct traffic through a specific router, you can adjust the metrics.
```ios
! On R4
interface Ethernet0/1
 isis metric 15
```

Route leaking allows a Level-1-2 router to advertise Level-2 routes into the Level-1 area. In Cisco IOS, this requires an access-list or route-map.
```ios
! On R3 (Route Leaking to Level 1)
access-list 10 permit any
router isis 1
 redistribute isis ip level-2 into level-1 distribute-list 10
```

### Step 5: Verification
Verify the IS-IS neighbors and the IS-IS routing table.
```ios
! Check IS-IS neighbors
R1# show isis neighbors

! Check IS-IS routing table
R4# show isis route
```
You should observe that R1 is the DIS on the broadcast segment and that Level-2 routes are successfully leaked into the Level-1 area on R3.
