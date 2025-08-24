
# Networking Fundamentals Lab

This lab uses Cisco Packet Tracer (or GNS3) to configure a small network with a router, a switch, and two PCs to demonstrate basic network connectivity.

## Topology

- **Router**: configured with DHCP to assign IP addresses to the PCs.
- **Switch**: connects devices together.
- **PC1 & PC2**: configured to receive IP addresses via DHCP or assigned static addresses.

## Steps

1. Create the topology in Packet Tracer or GNS3 with one router, one switch, and two PCs.
2. Configure the router with a DHCP pool for the PCs and assign a static IP to the router's LAN interface.
3. Connect the PCs to the switch and ensure they receive IP addresses from the router.
4. Test connectivity using `ping` and `traceroute` commands between the PCs and the router.

## Files

- `topology.pkt`: Packet Tracer file (not included here due to licensing).
- You can create your own Packet Tracer project file by following the steps above and save it as `topology.pkt`.
